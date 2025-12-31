
# man_views/views_chapter_2.py
import os  # [แก้ไข] เพิ่มการ import os เพื่อใช้ตรวจสอบนามสกุลไฟล์
import json, traceback
from io import BytesIO

from django.shortcuts import render, redirect
from django.http import JsonResponse, FileResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.conf import settings
from django.core.files.storage import default_storage
from django.contrib import messages
from django_ratelimit.decorators import ratelimit

from backend.models import DocChapter2
from man_doc.doc_function import _safe_parse_list, cleanup_orphaned_images
from man_doc.doc_chapter2 import generate_doc
from man_views import views_contents  
# from backend.security import verify_turnstile

# ---------- Constants ----------
ALLOWED_IMAGE_EXTS = {
    '.emf', '.wmf', '.jpg', '.jpeg', '.jfif', '.jpe', '.png', 
    '.bmp', '.dib', '.rle', '.gif', '.emz', '.wmz', '.tif', 
    '.tiff', '.svg', '.ico', '.heif', '.heic', '.hif', '.avif', '.webp'
}
MAX_IMAGE_SIZE_MB = 5

# ---------- Intro helpers (nested JSON) ----------
def intro_normalize(value):
    def clean_list(strings):
        return [str(s or "").strip() for s in (strings or []) if str(s or "").strip()]
    if isinstance(value, str):
        try:
            value = json.loads(value or "{}")
        except Exception:
            return {"paragraphs": clean_list((value or "").split("\n\n")), "subnodes": []}
    if isinstance(value, list):
        return {"paragraphs": clean_list(value), "subnodes": []}
    if isinstance(value, dict):
        paras = clean_list(value.get("paragraphs") or [])
        subs = []
        for it in (value.get("subnodes") or []):
            it = it or {}
            subs.append({
                "title": str(it.get("title") or "").strip(),
                "paragraphs": clean_list(it.get("paragraphs") or []),
            })
        return {"paragraphs": paras, "subnodes": subs}
    return {"paragraphs": [], "subnodes": []}

def intro_to_text(intro_dict, chapter_no="2"):
    data = intro_normalize(intro_dict)
    lines = []
    for p in data["paragraphs"]:
        lines.append(p)
    for i, sub in enumerate(data["subnodes"], start=1):
        head_no = f"{chapter_no}.{i}"
        title = (sub.get("title") or "").strip()
        lines.append(f"{head_no} {title}".strip())
        for para in (sub.get("paragraphs") or []):
            lines.append(para)
    return "\n\n".join([ln for ln in lines if str(ln).strip()])

def refresh_pics_urls(data):
    """
    [เพิ่มใหม่] วนลูปใน JSON เพื่อสร้าง URL ใหม่ (Signed URL) จาก pic_path ทุกครั้งที่โหลดหน้า
    เพื่อให้ลิงก์ที่หมดอายุ (ExpiredToken) กลับมาใช้งานได้
    """
    if isinstance(data, list):
        for item in data:
            refresh_pics_urls(item)
    elif isinstance(data, dict):
        # ถ้าเจอ pic_path ให้สร้าง pic_url ใหม่โดยใช้ default_storage
        if 'pic_path' in data and data['pic_path']:
            try:
                # default_storage.url() จะสร้าง Signed URL ใหม่ที่มีอายุการใช้งานตามค่าที่ตั้งไว้
                data['pic_url'] = default_storage.url(data['pic_path'])
            except Exception:
                data['pic_url'] = "" 
        
        # วนลูปเช็คใน key อื่นๆ (เช่น subnodes หรือ items)
        for key in data:
            refresh_pics_urls(data[key])


def update_json_pics_path(data, filename, saved_path, saved_url):
    """ค้นหาและอัปเดต Path รูปภาพ พร้อมลบสถานะรออัปโหลด"""
    if isinstance(data, list):
        for item in data: update_json_pics_path(item, filename, saved_path, saved_url)
    elif isinstance(data, dict):
        if data.get('temp_filename') == filename:
            data['pic_path'] = saved_path
            data['pic_url'] = saved_url
            data.pop('temp_filename', None) # [แก้ไข] ลบออกเพื่อให้ UI แสดง Path จริง
        for key in data: update_json_pics_path(data[key], filename, saved_path, saved_url)

@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def chapter_2_view(request):
    user = request.user
    row = DocChapter2.objects.filter(user=user).first()
    intro_struct = intro_normalize(getattr(row, "intro_body", {}))
    sections_list = _safe_parse_list(getattr(row, "sections_json", []), [])

    if not sections_list:
        sections_list = [
            {"title_no": "2.1", "title": "แนวคิดและทฤษฏีที่เกี่ยวข้อง", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "2.2", "title": "งานวิจัยที่เกี่ยวข้อง", "body_paragraphs": [], "pictures": [], "items": []},
        ]

    if request.method == "GET":
        
        # [แก้ไข] สร้าง URL ใหม่ให้รูปภาพทั้งหมดใน JSON ก่อนส่งไปแสดงผลที่หน้าเว็บ
        refresh_pics_urls(intro_struct)
        refresh_pics_urls(sections_list)
        
        current_start_page = views_contents.get_specific_chapter_start_page(request.user, 2)
        return render(request, "chapter_2.html", {
            "page_title": "บทที่ 2 เอกสารและงานวิจัยที่เกี่ยวข้อง",
            "initial": {"intro_paras": intro_struct, "sections": sections_list},
            "start_page": current_start_page,
        })

    action = (request.POST.get('action') or '').strip()

    if action == 'save':
        old_row = DocChapter2.objects.filter(user=request.user).first()
        if old_row:
            old_jsons = [old_row.intro_body, old_row.sections_json]
            new_jsons = [request.POST.get('intro_body', '{}'), request.POST.get('sections_json', '[]')]
            cleanup_orphaned_images(old_jsons, new_jsons, request.user, 2) 

        intro_raw = request.POST.get('intro_body', '{}')
        intro_data = intro_normalize(intro_raw)
        sections_raw = request.POST.get('sections_json', '[]')
        sections_data = _safe_parse_list(sections_raw, [])

        try:
            with transaction.atomic():
                # อัปโหลดรูปภาพขึ้น Cloud จริงๆ เฉพาะตอน Save
                uploaded_pics = request.FILES.getlist('pic_files')
                for upfile in uploaded_pics:
                    user_path = f'img/user_{request.user.username}/{upfile.name}'
                    saved_path = default_storage.save(user_path, upfile)
                    saved_url = default_storage.url(saved_path)
                    update_json_pics_path(intro_data, upfile.name, saved_path, saved_url)
                    update_json_pics_path(sections_data, upfile.name, saved_path, saved_url)

                DocChapter2.objects.update_or_create(
                    user=request.user,
                    defaults={
                        'chap_id': 2,
                        'intro_body': intro_data,
                        'sections_json': sections_data,
                        'updated_at': timezone.now(),
                    }
                )
                start_page = request.POST.get("start_page")
                # [แก้ไข] เรียกผ่าน views_contents
                views_contents.save_specific_chapter_start_page(request.user, 2, start_page)
                messages.success(request, '💾 บันทึกข้อมูล และ อัปโหลดรูปภาพเรียบร้อย')
                # หากเป็น fetch ให้ return JSON สำเร็จกลับไป เพื่อให้ JS สั่ง reload()
                if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'ok'})
        except Exception as e:
            messages.error(request, f'เกิดข้อผิดพลาดในการบันทึก: {str(e)}')
        return redirect(request.path)

    elif action == 'add_picture':
        try:
            upfile = request.FILES.get('pic_file')
            if not upfile:
                return JsonResponse({'status': 'error', 'message': 'ไม่พบไฟล์ (pic_file)'}, status=400)

            ext = os.path.splitext(upfile.name)[1].lower()
            if ext not in ALLOWED_IMAGE_EXTS:
                return JsonResponse({'status': 'error', 'message': f'ไม่รองรับไฟล์นามสกุล {ext}'}, status=400)

            if upfile.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
                return JsonResponse({'status': 'error', 'message': f'ไฟล์ใหญ่เกินกำหนด ({MAX_IMAGE_SIZE_MB}MB)'}, status=400)

            return JsonResponse({
                "status": "ok", 
                "message": "ไฟล์ถูกต้อง พร้อมสำหรับการบันทึก", 
                "temp_filename": upfile.name
            })
        except Exception:
            return JsonResponse({'status': 'error', 'message': 'Validation failed'}, status=500)

    if action == "generate_doc":
        try:
            intro_text = intro_to_text(request.POST.get('intro_body', '{}'), chapter_no="2")
            sections = _safe_parse_list(request.POST.get('sections_json', '[]'), [])
            def extract_all_pictures(sections_list):
                pics = []
                def walk(node):
                    if not isinstance(node, dict): return
                    if isinstance(node.get("pictures"), list):
                        pics.extend([p for p in node["pictures"] if p])
                    for ch in (node.get("children") or []): walk(ch)
                if isinstance(sections_list, list):
                    for sec in sections_list:
                        if not isinstance(sec, dict): continue
                        if isinstance(sec.get("pictures"), list):
                            pics.extend([p for p in sec["pictures"] if p])
                        for nd in (sec.get("items") or []): walk(nd)
                return pics
            all_pics = extract_all_pictures(sections)
            start_page = views_contents.get_specific_chapter_start_page(request.user, 2)
            doc = generate_doc(intro_body=intro_text, sections_json=sections, pictures=all_pics, media_root=settings.MEDIA_ROOT, start_page=start_page)
            bio = BytesIO(); doc.save(bio); bio.seek(0)
            resp = FileResponse(bio, as_attachment=True, filename="chapter2.docx", content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
            resp["Cache-Control"] = "no-store"
            return resp
        except Exception:
            messages.error(request, f'Generate failed: {traceback.format_exc()}')
            return redirect(request.path)

    return redirect(request.path)