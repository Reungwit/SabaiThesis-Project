# man_views/views_chapter_2.py
import os
import json, traceback
from io import BytesIO

from django.shortcuts import render, redirect
from django.http import JsonResponse, FileResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.conf import settings
from django.core.files.storage import default_storage, FileSystemStorage # [แก้ไข] เพิ่ม FileSystemStorage
from django.contrib import messages
from django_ratelimit.decorators import ratelimit

from backend.models import DocChapter2
from man_doc.doc_function import _safe_parse_list, cleanup_orphaned_images
from man_doc.doc_chapter2 import generate_doc
from man_views import views_contents  

# สร้าง Storage สำหรับจัดการไฟล์ในเครื่อง (ใช้ควบคู่กับ Cloud) 
local_storage = FileSystemStorage()

# ---------- Constants (คงเดิม) ----------
ALLOWED_IMAGE_EXTS = {
    '.emf', '.wmf', '.jpg', '.jpeg', '.jfif', '.jpe', '.png', 
    '.bmp', '.dib', '.rle', '.gif', '.emz', '.wmz', '.tif', 
    '.tiff', '.svg', '.ico', '.heif', '.heic', '.hif', '.avif', '.webp'
}
MAX_IMAGE_SIZE_MB = 2

# ---------- Intro helpers (ฟังก์ชันเดิมทั้งหมด - ห้ามตัด) ----------
def intro_normalize(value):
    def clean_list(strings):
        return [str(s or "").strip() for s in (strings or []) if str(s or "").strip()]
    if isinstance(value, str):
        try: value = json.loads(value or "{}")
        except Exception: return {"paragraphs": clean_list((value or "").split("\n\n")), "subnodes": []}
    if isinstance(value, list): return {"paragraphs": clean_list(value), "subnodes": []}
    if isinstance(value, dict):
        paras = clean_list(value.get("paragraphs") or [])
        subs = []
        for it in (value.get("subnodes") or []):
            it = it or {}
            subs.append({
                "title": str(it.get("title") or "").strip(),
                "paragraphs": clean_list(it.get("paragraphs") or []),
            })
        out = {"paragraphs": paras, "subnodes": subs}
        if isinstance(value, dict) and "chapter_title" in value:
            out["chapter_title"] = value["chapter_title"]
        return out
    return {"paragraphs": [], "subnodes": []}

def intro_to_text(intro_dict, chapter_no="2"):
    data = intro_normalize(intro_dict)
    lines = []
    for p in data["paragraphs"]: lines.append(p)
    for i, sub in enumerate(data["subnodes"], start=1):
        head_no = f"{chapter_no}.{i}"
        title = (sub.get("title") or "").strip()
        lines.append(f"{head_no} {title}".strip())
        for para in (sub.get("paragraphs") or []): lines.append(para)
    return "\n\n".join([ln for ln in lines if str(ln).strip()])


def extract_pics(sections_list):
    """ดึงข้อมูลรูปภาพทั้งหมดจากโครงสร้าง Tree ของ Section"""
    pics = []
    def walk(node):
        if not isinstance(node, dict): return
        # ดึงรูปจาก Key 'pictures'
        if isinstance(node.get("pictures"), list):
            pics.extend([p for p in node["pictures"] if p])
        # วนลูปตามโครงสร้างลูก (items หรือ children)
        for ch in (node.get("items") or node.get("children") or []):
            walk(ch)
            
    for sec in sections_list:
        if not isinstance(sec, dict): continue
        if isinstance(sec.get("pictures"), list):
            pics.extend([p for p in sec["pictures"] if p])
        for nd in (sec.get("items") or []):
            walk(nd)
    return pics

def refresh_pics_urls(data):
    """[Local-First] เช็คในเครื่องก่อน ถ้าไม่เจอค่อยไป Cloud"""
    if isinstance(data, list):
        for item in data: refresh_pics_urls(item)
    elif isinstance(data, dict):
        if 'pic_path' in data and data['pic_path']:
            path = data['pic_path']
            # เช็คว่ามีไฟล์ในโฟลเดอร์ Media ในเครื่องจริงไหม
            local_full_path = os.path.join(settings.MEDIA_ROOT, path)
            
            if os.path.exists(local_full_path):
                # 1. เจอในเครื่อง -> ใช้ URL เครื่อง (/media/...)
                data['pic_url'] = f"{settings.MEDIA_URL}{path}"
            else:
                # 2. ไม่เจอในเครื่อง -> ไปดึงจาก Cloud
                try:
                    data['pic_url'] = default_storage.url(path)
                except Exception:
                    data['pic_url'] = "" 
        
        for key in data:
            if key != 'pic_path': # เลี่ยง loop ซ้ำซ้อน
                refresh_pics_urls(data[key])

def update_json_pics_path(data, filename, saved_path, saved_url):
    """ค้นหาและอัปเดต Path รูปภาพ"""
    if isinstance(data, list):
        for item in data: update_json_pics_path(item, filename, saved_path, saved_url)
    elif isinstance(data, dict):
        if data.get('temp_filename') == filename:
            data['pic_path'] = saved_path
            data['pic_url'] = saved_url
            data.pop('temp_filename', None)
        for key in data: update_json_pics_path(data[key], filename, saved_path, saved_url)

@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def chapter_2_view(request):
    user = request.user
    row = DocChapter2.objects.filter(user=user).first()
    
    # ดึงข้อมูลเริ่มต้น
    intro_struct = intro_normalize(getattr(row, "intro_body", {}))
    sections_list = _safe_parse_list(getattr(row, "sections_json", []), [])

    if not sections_list:
        sections_list = [
            {"title_no": "2.1", "title": "แนวคิดและทฤษฏีที่เกี่ยวข้อง", "body_paragraphs": [], "pictures": [], "items": []},
            {"title_no": "2.2", "title": "งานวิจัยที่เกี่ยวข้อง", "body_paragraphs": [], "pictures": [], "items": []},
        ]

    # --- ส่วน GET: เรียกใช้ refresh_pics_urls (เลียนแบบ Chapter 3)  ---
    if request.method == "GET":
        refresh_pics_urls(intro_struct)
        refresh_pics_urls(sections_list)
        
        current_start_page = views_contents.get_specific_chapter_start_page(user, 2)
        return render(request, "chapter_2.html", {
            "page_title": "บทที่ 2 เอกสารและงานวิจัยที่เกี่ยวข้อง",
            "initial": {
                "chapter_title": intro_struct.get("chapter_title", "เอกสารและงานวิจัยที่เกี่ยวข้อง"),
                "deep_format": intro_struct.get("deep_format", "numbered"),
                "intro_paras": intro_struct,
                "sections": sections_list,
            },
            "start_page": current_start_page,
        })

    # --- ส่วน POST Handling ---
    action = (request.POST.get('action') or '').strip()
    
    # เตรียมข้อมูล JSON สำหรับใช้งานในทุก Action
    intro_in_raw = request.POST.get('intro_body', '{}')
    secs_in_raw = request.POST.get('sections_json', '[]')
    intro_in = intro_normalize(intro_in_raw)
    
    chapter_title_in = request.POST.get("chapter_title", "เอกสารและงานวิจัยที่เกี่ยวข้อง").strip()
    deep_format_in = request.POST.get("deep_format", "numbered").strip()
    
    intro_in["chapter_title"] = chapter_title_in
    intro_in["deep_format"] = deep_format_in
    
    secs_in = _safe_parse_list(secs_in_raw, [])

    # 1. Action: SAVE (ลอจิกเซฟคู่แบบ Chapter 3) 
    if action == 'save':
        old_row = DocChapter2.objects.filter(user=user).first()
        if old_row:
            old_jsons = [old_row.intro_body, old_row.sections_json]
            new_jsons = [intro_in_raw, secs_in_raw]
            cleanup_orphaned_images(old_jsons, new_jsons, user, 2) 

        try:
            with transaction.atomic():
                uploaded_pics = request.FILES.getlist('pic_files')
                for upfile in uploaded_pics:
                    # กำหนด Path ให้ชัดเจน
                    user_path = f'img/user_{user.username}/{upfile.name}'
                    
                    # --- 1. เซฟลงเครื่อง (Local) ---
                    # ถ้าไฟล์เดิมมีอยู่แล้ว ให้ลบทิ้งก่อนเพื่อใช้ไฟล์ใหม่ในชื่อเดิม (หรือจะปล่อยให้ FS จัดการก็ได้)
                    if local_storage.exists(user_path):
                        local_storage.delete(user_path)
                    local_storage.save(user_path, upfile)
                    
                    # --- 2. เซฟลง Cloud (GCS) ---
                    upfile.seek(0) # รีเซ็ต pointer ไฟล์ก่อนเซฟอีกครั้ง
                    if default_storage.exists(user_path):
                        default_storage.delete(user_path)
                    saved_path = default_storage.save(user_path, upfile)
                    
                    # ดึง URL สำหรับแสดงผลทันที (พยายามใช้ Local URL ก่อน)
                    saved_url = f"{settings.MEDIA_URL}{saved_path}"
                    
                    update_json_pics_path(intro_in, upfile.name, saved_path, saved_url)
                    update_json_pics_path(secs_in, upfile.name, saved_path, saved_url)

                DocChapter2.objects.update_or_create(
                    user=user,
                    defaults={
                        'chap_id': 2,
                        'intro_body': intro_in,
                        'sections_json': secs_in,
                        'updated_at': timezone.now(),
                    }
                )
                views_contents.save_specific_chapter_start_page(user, 2, request.POST.get("start_page"))
                messages.success(request, '💾 บันทึกข้อมูลและอัปโหลดรูปภาพเรียบร้อย')
                
                if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'ok'})
            return redirect(request.path)
        except Exception as e:
            messages.error(request, f'เกิดข้อผิดพลาดในการบันทึก: {str(e)}')
            return redirect(request.path)

    # 2. Action: ADD_PICTURE (Validation เดิม)
    elif action == 'add_picture':
        try:
            upfile = request.FILES.get('pic_file')
            if not upfile: return JsonResponse({'status': 'error', 'message': 'ไม่พบไฟล์'}, status=400)
            return JsonResponse({"status": "ok", "temp_filename": upfile.name})
        except Exception: return JsonResponse({'status': 'error', 'message': 'ล้มเหลว'}, status=500)

    # 3. Action: GENERATE_DOC (ปรับปรุงโครงสร้างเพื่อไม่ให้ชนกับ Save) 
    elif action in ("generate_doc", "generate_docx"):
        try:
            # 1. แปลง Intro เป็น Text สำหรับ Word
            intro_text = intro_to_text(intro_in, chapter_no="2")
            
            # 2. ดึงรูปภาพทั้งหมด
            all_pics = extract_pics(secs_in)
            
            # 3. เตรียมข้อมูล pic_url ให้เป็น Local Path หากมีไฟล์อยู่ในเครื่อง (ช่วยให้ Word เจนเร็วขึ้น)
            for p in all_pics:
                if p.get('pic_path'):
                    local_p = os.path.join(settings.MEDIA_ROOT, p['pic_path'])
                    if os.path.exists(local_p):
                        # ถ้ามีไฟล์ในเครื่อง ให้ส่ง Local Path ไปเลย (get_image_stream จะจัดการต่อเอง)
                        p['pic_url'] = local_p 

            start_page = views_contents.get_specific_chapter_start_page(user, 2)
            
            doc = generate_doc(
                intro_body=intro_text, 
                sections_json=secs_in, 
                pictures=all_pics, 
                media_root=settings.MEDIA_ROOT, 
                start_page=start_page,
                chapter_title=chapter_title_in,
                deep_format=deep_format_in
            )
            
            bio = BytesIO(); doc.save(bio); bio.seek(0)
            resp = FileResponse(bio, as_attachment=True, filename="chapter2.docx", 
                                content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
            resp["Cache-Control"] = "no-store"
            return resp
        except Exception:
            messages.error(request, f'สร้างเอกสารล้มเหลว: {traceback.format_exc()}')
            return redirect(request.path)

    return redirect(request.path)