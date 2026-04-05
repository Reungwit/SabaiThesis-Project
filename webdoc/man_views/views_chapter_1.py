# man_views/views_chapter_1.py
from __future__ import annotations
import json
from io import BytesIO
from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils import timezone

from backend.models import DocChapter1 as Chapter1
from man_doc.doc_chapter1 import doc_chapter1
from man_doc.doc_function import _safe_parse_list
from django_ratelimit.decorators import ratelimit
from . import views_contents 
from backend.security import verify_turnstile
from django.conf import settings

def _safe_parse_json(raw_str: str, default: Any):
    try: return json.loads(raw_str)
    except Exception: return default

@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def chapter_1_view(request: HttpRequest) -> HttpResponse:
    user = request.user
    user_pk = getattr(user, "user_id", None) or getattr(user, "id", None)
    row = Chapter1.objects.filter(user_id=user_pk).order_by("-updated_at").first()

    db_intro = _safe_parse_json(getattr(row, "intro_body", "{}"), {})
    db_sections = _safe_parse_list(getattr(row, "sections_json", "[]"), [])

    if request.method == "POST":
        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     return render(request, "chapter_1.html", {
        #         "initial": {
        #             "intro_body_json": db_intro,
        #             "chapter1_json": db_sections,
        #             "intro_body": "",
        #         },
        #         "start_page": views_contents.get_specific_chapter_start_page(request.user, 1),
        #         "turnstile_site_key": settings.TURNSTILE_SITE_KEY,
        #         "turnstile_error": 'กรุณายืนยันตัวตนก่อน'
        #     })
        
        action = (request.POST.get("action") or "").strip()
        intro_body_raw = request.POST.get("intro_body", "{}")
        sections_raw = request.POST.get("chapter1_json", "[]")

        intro_json = _safe_parse_json(intro_body_raw, {})
        # เพิ่มดึง chapter_title และ deep_format
        chapter_title_in = request.POST.get("chapter_title", "บทนำ").strip()
        deep_format_in = request.POST.get("deep_format", "numbered").strip()
        
        intro_json['chapter_title'] = chapter_title_in
        intro_json['deep_format'] = deep_format_in
        
        # อัปเดต intro_body_raw ที่ผ่านการแก้ไขแล้ว เพื่อเตรียมบันทึกลง DB
        intro_body_raw_to_save = json.dumps(intro_json, ensure_ascii=False)

        sections_list = _safe_parse_list(sections_raw, [])

        try:
            if action == "save":
                if not row:
                    row = Chapter1(user_id=user_pk)
                row.intro_body = intro_body_raw_to_save
                row.sections_json = sections_list
                row.updated_at = timezone.now()
                row.save()
                
                # บันทึกเลขหน้า
                start_page = request.POST.get("start_page")
                views_contents.save_specific_chapter_start_page(request.user, 1, start_page)
                
                messages.success(request, "💾 บันทึกข้อมูลบทที่ 1 เรียบร้อย")
                db_intro = intro_json
                db_sections = sections_list

            elif action == "generate_docx":
                #ประกาศตัวแปร intro_text_for_doc ตรงนี้ให้ชัดเจน
                intro_paras = intro_json.get("paragraphs", [])
                intro_text_for_doc = "\n\n".join(
                    p.strip() for p in intro_paras if str(p).strip()
                )
                
                # ดึง start_page มาส่งให้ doc_chapter1
                start_page_val = views_contents.get_specific_chapter_start_page(request.user, 1)

                # ส่ง start_page และ deep_format เข้าไปในฟังก์ชัน
                doc = doc_chapter1(
                    intro_text_for_doc, 
                    sections_list, 
                    start_page=start_page_val, 
                    chapter_title=chapter_title_in,
                    deep_format=deep_format_in
                )

                buf = BytesIO()
                doc.save(buf)
                buf.seek(0)
                return FileResponse(
                    buf,
                    as_attachment=True,
                    filename="chapter1.docx",
                    content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            else:
                messages.info(request, "ยังไม่รองรับการทำงานนี้")

        except Exception as e:
            messages.error(request, f"เกิดข้อผิดพลาด: {type(e).__name__}: {e}")

    # ส่วน GET: ดึงค่า start_page มาแสดง
    current_start_page = views_contents.get_specific_chapter_start_page(request.user, 1)

    return render(request, "chapter_1.html", {
        "initial": {
            "chapter_title": db_intro.get("chapter_title", "บทนำ"),
            "deep_format": db_intro.get("deep_format", "numbered"),
            "intro_body_json": db_intro,
            "chapter1_json": db_sections,
            "intro_body": "",
        },
        "start_page": current_start_page,
        "turnstile_site_key": settings.TURNSTILE_SITE_KEY,
    })