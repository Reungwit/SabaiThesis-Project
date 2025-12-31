# man_views/views_chapter_4.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import json
import os
from backend.models import DocChapter4
from django.http import HttpResponse, JsonResponse
from django.conf import settings
import io
import traceback
from django.core.files.storage import default_storage, FileSystemStorage
from django_ratelimit.decorators import ratelimit

from man_doc.doc_chapter4 import doc_chapter4

from . import views_contents
from backend.security import verify_turnstile
from django.conf import settings
from man_doc.doc_function import cleanup_orphaned_images
from django.db import transaction

ALLOWED_IMAGE_EXTS = {
    '.emf', '.wmf', '.jpg', '.jpeg', '.jfif', '.jpe', '.png', 
    '.bmp', '.dib', '.rle', '.gif', '.emz', '.wmz', '.tif', 
    '.tiff', '.svg', '.ico', '.heif', '.heic', '.hif', '.avif', '.webp'
}
MAX_IMAGE_SIZE_MB = 5

def update_json_pics_path(data, filename, saved_path, saved_url):
    """ วนลูปหา Node ที่รอไฟล์รูปชื่อ filename และอัปเดต Path จริง """
    if isinstance(data, list):
        for item in data: update_json_pics_path(item, filename, saved_path, saved_url)
    elif isinstance(data, dict):
        if data.get('temp_filename') == filename:
            data['pic_path'] = saved_path
            data['pic_url'] = saved_url
            data.pop('temp_filename', None) # ลบชื่อชั่วคราวออก
        for key in data: update_json_pics_path(data[key], filename, saved_path, saved_url)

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
    if hasattr(DocChapter4, "_meta") and any(f.name == name for f in DocChapter4._meta.fields):
        defaults[name] = value

def splitSectionsAndTables(sections):
    found_tables = []
    def clean(node):
        if isinstance(node, dict):
            node = dict(node)
            if "tables" in node and isinstance(node["tables"], list):
                found_tables.extend(node["tables"]); node.pop("tables", None)
            if "rows" in node and isinstance(node["rows"], list):
                found_tables.append({"rows": node["rows"]}); node.pop("rows", None)
            for k in ("mains", "children", "items"):
                if k in node and isinstance(node[k], list): node[k] = [clean(x) for x in node[k]]
            return node
        if isinstance(node, list): return [clean(x) for x in node]
        return node
    cleaned = clean(sections)
    return cleaned, found_tables

# [เพิ่ม] สร้าง Storage สำหรับจัดการไฟล์ในเครื่อง
local_storage = FileSystemStorage()

# [เพิ่ม] ฟังก์ชันช่วยดึงรูปภาพทั้งหมด
def extract_pics(sections_list):
    pics = []
    def walk(node):
        if not isinstance(node, dict): return
        if isinstance(node.get("pictures"), list):
            pics.extend([p for p in node["pictures"] if p])
        for ch in (node.get("items") or node.get("children") or []):
            walk(ch)
    for sec in sections_list:
        if not isinstance(sec, dict): continue
        if isinstance(sec.get("pictures"), list):
            pics.extend([p for p in sec["pictures"] if p])
        for nd in (sec.get("items") or []):
            walk(nd)
    return pics

# [แก้ไข] ปรับให้เช็คในเครื่องก่อน (Local-First)
def refresh_pics_urls(data):
    if isinstance(data, list):
        for item in data: refresh_pics_urls(item)
    elif isinstance(data, dict):
        if 'pic_path' in data and data['pic_path']:
            path = data['pic_path']
            # 1. เช็คในเครื่องก่อน
            local_full_path = os.path.join(settings.MEDIA_ROOT, path)
            if os.path.exists(local_full_path):
                data['pic_url'] = f"{settings.MEDIA_URL}{path}"
            else:
                # 2. ถ้าไม่เจอค่อยไป Cloud
                try:
                    data['pic_url'] = default_storage.url(path)
                except Exception:
                    data['pic_url'] = "" 
        for key in data: refresh_pics_urls(data[key])

@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)

def chapter_4_view(request):
    user = request.user
    row = DocChapter4.objects.filter(user=user).order_by('-updated_at').first()

    db_intro_raw = readField(row, 'intro_body', default='')
    db_secs_raw = readField(row, 'sections_json', default=[])
    db_tbls_raw = readField(row, 'tb_sections_json', default=[])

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
            {"title_no": "4.1", "title": "ผลการทดลอง", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "4.2", "title": "ผลการดำเนินงาน", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "4.3", "title": "การประเมินประสิทธิภาพ", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "4.4", "title": "สรุปผลการดำเนินงาน", "body_paragraphs": [], "pictures": [], "items": []},
        ]

    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip()

        intro_in_raw = request.POST.get('intro_body', '')
        secs_in_raw = request.POST.get('sections_json', '')
        tbls_in_raw = request.POST.get('tb_sections_json', request.POST.get('chapter4_tables_json', ''))

        intro_in = coerceJsonObj(intro_in_raw, db_intro)
        secs_in = coerceJsonList(secs_in_raw, db_secs)
        tbls_in = coerceJsonList(tbls_in_raw, db_tbls)

        secs_clean, secs_tables = splitSectionsAndTables(secs_in)
        secs_in = secs_clean

        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     start_page = views_contents.get_specific_chapter_start_page(request.user, 4)
        #     return render(request, 'chapter_4.html', {
        #         'initial': {'intro_body': db_intro, 'sections': db_secs, 'tables': db_tbls},
        #         'start_page': start_page,
        #         'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
        #         'turnstile_error': 'กรุณายืนยันตัวตนก่อน'
        #     })

        if action == 'save':
            # --- ส่วนการทำความสะอาดรูปที่ไม่ได้ใช้ (คงเดิม) ---
            old_row = DocChapter4.objects.filter(user=user).first()
            if old_row:
                old_jsons = [old_row.intro_body, old_row.sections_json, old_row.tb_sections_json]
                new_jsons = [intro_in_raw, secs_in_raw, tbls_in_raw]
                cleanup_orphaned_images(old_jsons, new_jsons, user, 4)
            
            # --- ส่วนใหม่: อัปโหลดรูปภาพหลายไฟล์ ---
            try:
                with transaction.atomic():
                    uploaded_pics = request.FILES.getlist('pic_files')
                    for upfile in uploaded_pics:
                        user_path = f'img/user_{user.username}/{upfile.name}'
                        
                        # --- 1. เซฟลงเครื่อง (Local) ---
                        if local_storage.exists(user_path):
                            local_storage.delete(user_path)
                        local_storage.save(user_path, upfile)
                        
                        # --- 2. เซฟลง Cloud (GCS) ---
                        upfile.seek(0) # รีเซ็ต pointer
                        if default_storage.exists(user_path):
                            default_storage.delete(user_path)
                        saved_path = default_storage.save(user_path, upfile)
                        
                        # ใช้ URL จากเครื่องเพื่อแสดงผลทันที
                        saved_url = f"{settings.MEDIA_URL}{saved_path}"
                        
                        update_json_pics_path(intro_in, upfile.name, saved_path, saved_url)
                        update_json_pics_path(secs_in, upfile.name, saved_path, saved_url)
                        update_json_pics_path(tbls_in, upfile.name, saved_path, saved_url)

                    # บันทึกลงฐานข้อมูล
                    defaults = {'chap_id': 4, 'updated_at': timezone.now()}
                    putField(defaults, 'intro_body', intro_in)
                    putField(defaults, 'sections_json', secs_in)
                    putField(defaults, 'tb_sections_json', tbls_in)

                    DocChapter4.objects.update_or_create(user=user, defaults=defaults)
                    
                    start_page = request.POST.get("start_page")
                    views_contents.save_specific_chapter_start_page(request.user, 4, start_page)

                messages.success(request, '💾 บันทึกข้อมูล และ อัปโหลดรูปภาพเรียบร้อย', extra_tags='chapter4')
                
               
                initial = {'intro_body': intro_in, 'sections': secs_in, 'tables': tbls_in}
                if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'ok'})
                return render(request, 'chapter_4.html', {'initial': initial, 'start_page': start_page})
            
            except Exception as e:
                messages.error(request, f'เกิดข้อผิดพลาดในการบันทึก: {str(e)}')
                return render(request, 'chapter_4.html', {'initial': {'intro_body': db_intro, 'sections': db_secs, 'tables': db_tbls}})

        elif action == 'add_picture':
            # เปลี่ยนเป็นการแค่ตรวจสอบไฟล์ (Validation) ไม่เซฟลง Cloud ทันที
            try:
                upfile = request.FILES.get('pic_file')
                if not upfile: 
                    return JsonResponse({'status': 'error', 'message': 'ไม่พบไฟล์'}, status=400)
                ext = os.path.splitext(upfile.name)[1].lower()
                if ext not in ALLOWED_IMAGE_EXTS:
                    return JsonResponse({'status': 'error', 'message': f'ไม่รองรับไฟล์นามสกุล {ext}'}, status=400)

                if upfile.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
                    return JsonResponse({'status': 'error', 'message': f'ไฟล์ใหญ่เกินกำหนด ({MAX_IMAGE_SIZE_MB}MB)'}, status=400)
                # ตรวจสอบขนาดหรือประเภทไฟล์ที่นี่ได้
                return JsonResponse({
                    "status": "ok", 
                    "message": "พร้อมสำหรับการบันทึก", 
                    "temp_filename": upfile.name
                })
            except Exception:
                return JsonResponse({'status': 'error', 'message': 'Validation failed'}, status=500)
        start_page = views_contents.get_specific_chapter_start_page(request.user, 4)
        if action in ('generate_doc', 'generate_docx'):
            media_root = getattr(settings, 'MEDIA_ROOT', '') or ''
            doc = doc_chapter4(intro_body=intro_in, sections_json=secs_in, tables_json=tbls_in, media_root=media_root,start_page=start_page)
            buf = io.BytesIO()
            doc.save(buf)
            buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type=('application/vnd.openxmlformats-officedocument.wordprocessingml.document'))
            resp['Content-Disposition'] = 'attachment; filename="chapter4.docx"'
            return resp

    # GET
     # [เพิ่มโค้ดส่วนนี้] อัปเดตลิงก์รูปภาพในข้อมูลทุกก้อน
    refresh_pics_urls(db_intro)
    refresh_pics_urls(db_secs)
    refresh_pics_urls(db_tbls)
    initial = {'intro_body': db_intro, 'sections': db_secs, 'tables': db_tbls}
    start_page = views_contents.get_specific_chapter_start_page(request.user, 4)
    return render(request, 'chapter_4.html', {
        'initial': initial,
        'start_page': start_page,
        'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
    })