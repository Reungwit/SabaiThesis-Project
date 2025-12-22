# views_chapter_3.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import json
from webdoc.man_doc.doc_function import cleanup_orphaned_images
from webdoc.backend.models import DocChapter3
from django.http import HttpResponse, JsonResponse
from django.conf import settings
import io
import traceback
from django.core.files.storage import default_storage

from webdoc.man_doc.doc_chapter3 import doc_chapter3
from . import views_contents
from django_ratelimit.decorators import ratelimit
from webdoc.backend.security import verify_turnstile
from django.conf import settings


# ... (คงส่วน Helper functions ไว้เหมือนเดิม: parseMaybeJson, coerceJsonList, etc.) ...
# เพื่อความกระชับ ขอละส่วน Helpers ไว้ (ให้ใช้ code เดิมได้เลย)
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
        secs_in = coerceJsonList(secs_in_raw, db_secs)
        tbls_in = coerceJsonList(tbls_in_raw, db_tbls)

        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     start_page = views_contents.get_specific_chapter_start_page(request.user, 3)
        #     return render(request, 'chapter_3.html', {
        #         'initial': {'intro_body': db_intro, 'sections': db_secs, 'tables': db_tbls},
        #         'start_page': start_page,
        #         'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
        #         'turnstile_error': 'กรุณายืนยันตัวตนก่อน'
        #     })

        secs_clean, secs_tables = splitSectionsAndTables(secs_in)
        secs_in = secs_clean

        if action == 'save':

        #    # 1. ดึงข้อมูลดิบชุดปัจจุบันใน DB มาเก็บไว้
        #     old_row = DocChapter3.objects.filter(user=user).first()
            
        #     # 2. เตรียมข้อมูล (วางไว้หลังการประกาศตัวแปร raw ข้อมูลใหม่)
        #     if old_row:
        #         # ดึงฟิลด์ที่มีใน Model บทที่ 3
        #         old_jsons = [old_row.intro_body, old_row.sections_json, old_row.tb_sections_json]
        #         # ข้อมูลใหม่จากหน้าเว็บ (intro_in_raw, secs_in_raw, tbls_in_raw)
        #         new_jsons = [intro_in_raw, secs_in_raw, tbls_in_raw]
                
        #         # 3. เรียกฟังก์ชันตรวจสอบ (วิธีใหม่ที่เช็คใน Python ไม่พึ่ง icontains)
        #         cleanup_orphaned_images(old_jsons, new_jsons, user)
                
                
            old_row = DocChapter3.objects.filter(user=user).first()
            if old_row:
                old_jsons = [old_row.intro_body, old_row.sections_json, old_row.tb_sections_json]
                new_jsons = [intro_in_raw, secs_in_raw, tbls_in_raw]
                # ส่งเลข 3 เข้าไปด้วย
                cleanup_orphaned_images(old_jsons, new_jsons, user, 3)
            # ---------------------------------------
            
            defaults = {'chap_id': 3, 'updated_at': timezone.now()}
            putField(defaults, 'intro_body', intro_in)
            putField(defaults, 'sections_json', secs_in)
            putField(defaults, 'tb_sections_json', tbls_in)
            putField(defaults, 'chapter3_tables_json', tbls_in)

            DocChapter3.objects.update_or_create(user=user, defaults=defaults)
            
            # [แก้ไข] บันทึก start_page
            start_page = request.POST.get("start_page")
            views_contents.save_specific_chapter_start_page(request.user, 3, start_page)

            messages.add_message(request, messages.SUCCESS, '💾 บันทึกข้อมูลบทที่ 3 เรียบร้อยแล้ว', extra_tags='chapter3')
            initial = {'intro_body': intro_in, 'sections': secs_in, 'tables': tbls_in}
            
            # [แก้ไข] ส่ง start_page กลับไป
            return render(request, 'chapter_3.html', {'initial': initial, 'start_page': start_page})

        if action == 'get_data':
            messages.add_message(request, messages.INFO, '🔄 ดึงข้อมูลล่าสุดเรียบร้อยแล้ว', extra_tags='chapter3')
            initial = {'intro_body': db_intro, 'sections': db_secs, 'tables': db_tbls}
            # [แก้ไข] ดึง start_page ล่าสุด
            start_page = views_contents.get_specific_chapter_start_page(request.user, 3)
            return render(request, 'chapter_3.html', {'initial': initial, 'start_page': start_page})

        if action == 'add_picture':
            try:
                pic_name = request.POST.get('pic_name', '').strip()
                client_pic_no = request.POST.get('pic_no', '').strip()
                upfile = request.FILES.get('pic_file')
                if not upfile: return JsonResponse({'status': 'error', 'message': 'ไม่พบไฟล์'}, status=400)
                user_specific_path = f'img/user_{request.user.username}/{upfile.name}'
                saved_relative_path = default_storage.save(user_specific_path, upfile)
                saved_url = default_storage.url(saved_relative_path)
                picture_block = {"pic_no": client_pic_no, "pic_name": pic_name, "pic_path": saved_relative_path, "pic_url": saved_url}
                return JsonResponse({"status": "ok", "message": "อัปโหลดรูปสำเร็จ", "picture": picture_block})
            except Exception:
                return JsonResponse({'status': 'error', 'message': 'Upload failed', 'trace': traceback.format_exc()}, status=500)

        start_page = views_contents.get_specific_chapter_start_page(request.user, 3)
        if action in ('generate_doc', 'generate_docx'):
            media_root = getattr(settings, 'MEDIA_ROOT', '') or ''
            doc = doc_chapter3(intro_body=intro_in, sections_json=secs_in, tables_json=tbls_in, media_root=media_root,start_page=start_page)
            buf = io.BytesIO()
            doc.save(buf)
            buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type=('application/vnd.openxmlformats-officedocument.wordprocessingml.document'))
            resp['Content-Disposition'] = 'attachment; filename="chapter3.docx"'
            return resp

    # GET
    initial = {'intro_body': db_intro, 'sections': db_secs, 'tables': db_tbls}
    # [แก้ไข] ดึง start_page บทที่ 3
    start_page = views_contents.get_specific_chapter_start_page(request.user, 3)
    return render(request, 'chapter_3.html', {
        'initial': initial,
        'start_page': start_page,
        'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
    })