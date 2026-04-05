# views_chapter_3.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import json
from man_doc.doc_function import cleanup_orphaned_images
from backend.models import DocChapter3
from django.http import HttpResponse, JsonResponse
from django.conf import settings
import io
import traceback
from django.core.files.storage import default_storage
import os
from man_doc.doc_chapter3 import doc_chapter3
from . import views_contents
from django_ratelimit.decorators import ratelimit
from backend.security import verify_turnstile
from django.conf import settings
# เพิ่ม Import ด้านบน
from django.core.files.storage import FileSystemStorage, default_storage
# สร้าง Instance สำหรับจัดการไฟล์ในเครื่อง
local_storage = FileSystemStorage()
ALLOWED_IMAGE_EXTS = {
    '.emf', '.wmf', '.jpg', '.jpeg', '.jfif', '.jpe', '.png', 
    '.bmp', '.dib', '.rle', '.gif', '.emz', '.wmz', '.tif', 
    '.tiff', '.svg', '.ico', '.heif', '.heic', '.hif', '.avif', '.webp'
}
MAX_IMAGE_SIZE_MB = 2

def parseMaybeJson(s):
    try: return json.loads(s)
    except: return None

def coerceJsonList(v, default=None):
    if isinstance(v, list): return v
    if isinstance(v, str):
        s = v.strip(); f = parseMaybeJson(s)
        if isinstance(f, list): return f
        if isinstance(f, str):
            sc = parseMaybeJson(f)
            if isinstance(sc, list): return sc
    return list(default or [])

def coerceJsonObj(v, default=None):
    base = {"paragraphs": [], "items": [], "pictures": []}
    if isinstance(v, dict): base.update(v); base.setdefault("pictures", []); base.setdefault("paragraphs", []); base.setdefault("items", []); return base
    if isinstance(v, str):
        s = v.strip(); f = parseMaybeJson(s)
        if isinstance(f, dict): base.update(f); base.setdefault("pictures", []); base.setdefault("paragraphs", []); base.setdefault("items", []); return base
        if isinstance(f, str):
            sc = parseMaybeJson(f)
            if isinstance(sc, dict): base.update(sc); base.setdefault("pictures", []); base.setdefault("paragraphs", []); base.setdefault("items", []); return base
        if s: base["paragraphs"] = [s]; return base
    d = dict(default or base); d.setdefault("pictures", []); d.setdefault("paragraphs", []); d.setdefault("items", []); return d

def readField(row, *names, default=None):
    if not row: return default
    for n in names:
        if hasattr(row, n): return getattr(row, n)
    return default

def putField(defaults: dict, name: str, value):
    if hasattr(DocChapter3, "_meta") and any(f.name == name for f in DocChapter3._meta.fields):
        defaults[name] = value

def splitSectionsAndTables(sections):
    found_tables = []
    def clean(node):
        if isinstance(node, dict):
            node = dict(node)
            if "tables" in node and isinstance(node["tables"], list):
                found_tables.extend(node["tables"])
                # 🟢 แก้ไข: นำคำสั่ง node.pop("tables", None) ออกเพื่อให้ตารางคงอยู่ใน Section
            if "rows" in node and isinstance(node["rows"], list):
                found_tables.append({"rows": node["rows"]})
                # 🟢 แก้ไข: นำคำสั่ง node.pop("rows", None) ออก
            for k in ("mains", "children", "items"):
                if k in node and isinstance(node[k], list): node[k] = [clean(x) for x in node[k]]
            return node
        if isinstance(node, list): return [clean(x) for x in node]
        return node
    cleaned = clean(sections)
    return cleaned, found_tables

def refresh_pics_urls(data):
    """
    [เพิ่มใหม่] วนลูปใน JSON เพื่อสร้าง URL ใหม่ (Signed URL) จาก pic_path ทุกครั้งที่โหลดหน้า
    เพื่อให้ลิงก์ที่หมดอายุ (ExpiredToken) กลับมาใช้งานได้
    """
    if isinstance(data, list):
        for item in data: refresh_pics_urls(item)
    elif isinstance(data, dict):
        if 'pic_path' in data and data['pic_path']:
            path = data['pic_path']
            # 1. เช็คใน Local Storage ก่อน
            if local_storage.exists(path):
                data['pic_url'] = f"{settings.MEDIA_URL}{path}"
            else:
                # 2. ถ้าไม่เจอในเครื่อง ค่อยดึงจาก Cloud
                try:
                    data['pic_url'] = default_storage.url(path)
                except Exception:
                    data['pic_url'] = "" 
        
        for key in data: refresh_pics_urls(data[key])

def update_json_pics_path(data, filename, saved_path, saved_url):
    """ค้นหาและอัปเดต Path รูปภาพในโครงสร้าง JSON แบบ Recursive"""
    if isinstance(data, list):
        for item in data: update_json_pics_path(item, filename, saved_path, saved_url)
    elif isinstance(data, dict):
        # ตรวจสอบว่ารูปภาพนี้รอการอัปเดตหรือไม่ (เช็คจาก temp_filename)
        if data.get('temp_filename') == filename:
            data['pic_path'] = saved_path
            data['pic_url'] = saved_url
            data.pop('temp_filename', None) # ลบชื่อไฟล์ชั่วคราวออก
        # วนลูปค้นหาใน Key อื่นๆ (เช่น children, items)
        for key in data: update_json_pics_path(data[key], filename, saved_path, saved_url)

@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def chapter_3_view(request):
    user = request.user
    row = DocChapter3.objects.filter(user=user).order_by('-updated_at').first()
    
    db_intro_raw = readField(row, 'intro_body', default='')
    db_secs_raw = readField(row, 'sections_json', default=[])
    db_tbls_raw = readField(row, 'tb_sections_json', 'chapter3_tables_json', default=[])

    db_intro = coerceJsonObj(db_intro_raw, {"paragraphs": [], "items": [], "pictures": []})
    db_secs = coerceJsonList(db_secs_raw, [])
    db_tbls = coerceJsonList(db_tbls_raw, [])

    db_secs_clean, db_secs_tables = splitSectionsAndTables(db_secs)
    if db_secs_tables:
        db_tbls = db_tbls + db_secs_tables
        db_secs = db_secs_clean
    else:
        db_secs = db_secs_clean

    if not db_secs:
        db_secs = [
            {"title_no": "3.1", "title": "ประชากรและกลุ่มตัวอย่าง", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "3.2", "title": "เครื่องมือที่ใช้ในการวิจัย", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "3.3", "title": "วิธีการเก็บรวบรวมข้อมูล", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "3.4", "title": "การวิเคราะห์ข้อมูลและสถิติที่ใช้", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "3.5", "title": "การออกแบบระบบ/ตัวต้นแบบ(สิ่งประดิษฐ์)", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "3.6", "title": "การทดสอบระบบ/การทดสอบตัวต้นแบบ(สิ่งประดิษฐ์)", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "3.7", "title": "สรุป", "body_paragraphs": [], "pictures": [], "items": []},
        ]

    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip()
        
        intro_in_raw = request.POST.get('intro_body', '')
        secs_in_raw = request.POST.get('sections_json', '')
        tbls_in_raw = request.POST.get('tb_sections_json', request.POST.get('chapter3_tables_json', ''))

        intro_in = coerceJsonObj(intro_in_raw, db_intro)
        chapter_title_in = request.POST.get("chapter_title", "วิธีดำเนินการวิจัย").strip()
        deep_format_in = request.POST.get("deep_format", "numbered").strip()
        
        intro_in["chapter_title"] = chapter_title_in
        intro_in["deep_format"] = deep_format_in
        
        secs_in = coerceJsonList(secs_in_raw, db_secs)
        tbls_in = coerceJsonList(tbls_in_raw, db_tbls)

        secs_clean, secs_tables = splitSectionsAndTables(secs_in)
        secs_in = secs_clean

        # --- ส่วนที่แก้ไข: ปรับปรุงการ Save ให้รองรับการอัปโหลดพร้อมกันหลายรูป ---
        if action == 'save':
            old_row = DocChapter3.objects.filter(user=user).first()
            if old_row:
                old_jsons = [old_row.intro_body, old_row.sections_json, old_row.tb_sections_json]
                new_jsons = [intro_in_raw, secs_in_raw, tbls_in_raw]
                cleanup_orphaned_images(old_jsons, new_jsons, user, 3)

            try:
                # ใช้ transaction เพื่อให้มั่นใจว่าถ้าไฟล์เสีย ข้อมูลใน DB จะไม่บันทึก
                from django.db import transaction
                # ภายใน try-except ของ action == 'save'
                with transaction.atomic():
                    uploaded_pics = request.FILES.getlist('pic_files')
                    for upfile in uploaded_pics:
                        user_path = f'img/user_{request.user.username}/{upfile.name}'
                        
                        # --- 1. บันทึกลงเครื่อง (Local) ---
                        if local_storage.exists(user_path):
                            local_storage.delete(user_path)
                        local_storage.save(user_path, upfile)
                        
                        # --- 2. บันทึกลง Cloud (GCS) ---
                        upfile.seek(0) # รีเซ็ต pointer ก่อนเซฟอีกครั้ง
                        if default_storage.exists(user_path):
                            default_storage.delete(user_path)
                        saved_path = default_storage.save(user_path, upfile)
                        
                        # ใช้ URL จาก Local เป็นค่าเริ่มต้นสำหรับการแสดงผลทันทีหลังเซฟ
                        saved_url = f"{settings.MEDIA_URL}{saved_path}"
                        
                        update_json_pics_path(intro_in, upfile.name, saved_path, saved_url)
                        update_json_pics_path(secs_in, upfile.name, saved_path, saved_url)
                        update_json_pics_path(tbls_in, upfile.name, saved_path, saved_url)
                        
                    # บันทึกข้อมูล JSON ที่อัปเดต URL รูปภาพแล้วลงฐานข้อมูล
                    defaults = {'chap_id': 3, 'updated_at': timezone.now()}
                    putField(defaults, 'intro_body', intro_in)
                    putField(defaults, 'sections_json', secs_in)
                    putField(defaults, 'tb_sections_json', tbls_in)
                    putField(defaults, 'chapter3_tables_json', tbls_in)

                    DocChapter3.objects.update_or_create(user=user, defaults=defaults)
                    
                    # บันทึก start_page
                    start_page = request.POST.get("start_page")
                    views_contents.save_specific_chapter_start_page(request.user, 3, start_page)

                messages.add_message(request, messages.SUCCESS, '💾 บันทึกข้อมูล และ อัปโหลดรูปภาพเรียบร้อย', extra_tags='chapter3')
                
                initial = {'intro_body': intro_in, 'sections': secs_in, 'tables': tbls_in}
                if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'ok'})
                return render(request, 'chapter_3.html', {'initial': initial, 'start_page': start_page})

            except Exception as e:
                messages.error(request, f'เกิดข้อผิดพลาดในการบันทึก: {str(e)}')
                return redirect(request.path)

        # --- ส่วนที่แก้ไข: ปรับปรุงการเพิ่มรูป (ไม่ต้อง Save ลง Cloud ทันที) ---
        elif action == 'add_picture':
            try:
                # ฟังก์ชันนี้จะแค่ Validate ไฟล์เบื้องต้นเท่านั้น ส่วนการ Save จริงจะทำใน Action 'save'
                upfile = request.FILES.get('pic_file')
                if not upfile: 
                    return JsonResponse({'status': 'error', 'message': 'ไม่พบไฟล์'}, status=400)
                
                ext = os.path.splitext(upfile.name)[1].lower()
                if ext not in ALLOWED_IMAGE_EXTS:
                    return JsonResponse({'status': 'error', 'message': f'ไม่รองรับไฟล์นามสกุล {ext}'}, status=400)

                if upfile.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
                    return JsonResponse({'status': 'error', 'message': f'ไฟล์ใหญ่เกินกำหนด ({MAX_IMAGE_SIZE_MB}MB)'}, status=400)
                # คุณสามารถเพิ่มการตรวจนามสกุลไฟล์ที่นี่ได้เหมือนใน views_chapter_2.py
                return JsonResponse({
                    "status": "ok", 
                    "message": "ไฟล์ถูกต้อง พร้อมสำหรับการบันทึกพร้อมข้อมูล", 
                    "temp_filename": upfile.name
                })
                
            except Exception:
                return JsonResponse({'status': 'error', 'message': 'Validation failed'}, status=500)

        # --- ฟังก์ชันสร้างเอกสาร (คงเดิมตามความต้องการ) ---
        start_page = views_contents.get_specific_chapter_start_page(request.user, 3)
        if action in ('generate_doc', 'generate_docx'):
            media_root = getattr(settings, 'MEDIA_ROOT', '') or ''
            doc = doc_chapter3(
                intro_body=intro_in, 
                sections_json=secs_in, 
                tables_json=tbls_in, 
                media_root=media_root, 
                start_page=start_page, 
                chapter_title=chapter_title_in,
                deep_format=deep_format_in
            )
            buf = io.BytesIO()
            doc.save(buf)
            buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type=('application/vnd.openxmlformats-officedocument.wordprocessingml.document'))
            resp['Content-Disposition'] = 'attachment; filename="chapter3.docx"'
            return resp

    # GET
    
    # [เพิ่มโค้ดส่วนนี้] สั่ง Refresh URL ของรูปภาพทั้งหมดในทุกก้อนข้อมูลก่อนส่งไปหน้าเว็บ
    refresh_pics_urls(db_intro)
    refresh_pics_urls(db_secs)
    refresh_pics_urls(db_tbls)
    initial = {
        'chapter_title': db_intro.get('chapter_title', 'วิธีดำเนินการวิจัย'),
        'deep_format': db_intro.get('deep_format', 'numbered'),
        'intro_body': db_intro,
        'sections': db_secs,
        'tables': db_tbls,
    }
    # [แก้ไข] ดึง start_page บทที่ 3
    start_page = views_contents.get_specific_chapter_start_page(request.user, 3)
    return render(request, 'chapter_3.html', {
        'initial': initial,
        'start_page': start_page,
        'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
    })