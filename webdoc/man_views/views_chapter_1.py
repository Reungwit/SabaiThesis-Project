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


def _safe_parse_json(raw_str: str, default: Any):
    """
    แปลง string -> JSON dict/list แบบปลอดภัย
    """
    try:
        return json.loads(raw_str)
    except Exception:
        return default


DEFAULT_TITLES = [
    "ความเป็นมาและความสำคัญของปัญหา",
    "วัตถุประสงค์",
    "สมมติฐาน",
    "ขอบเขตการทำโครงงาน",
    "ข้อตกลงเบื้องต้น",
    "นิยามศัพท์เฉพาะ",
    "ประโยชน์ที่คาดว่าจะได้รับ",
]


@login_required
def chapter_1_view(request: HttpRequest) -> HttpResponse:
    user = request.user
    user_pk = getattr(user, "user_id", None) or getattr(user, "id", None)

    # หา row ของ user นี้ (มี 0 หรือ 1 แถว)
    row = Chapter1.objects.filter(user_id=user_pk).order_by("-updated_at").first()

    # ดึงค่าเริ่มต้นจาก DB (ใช้ตอน GET และ fallback หลังบันทึก)
    db_intro = _safe_parse_json(getattr(row, "intro_body", "{}"), {})
    db_sections = _safe_parse_list(getattr(row, "sections_json", "[]"), [])

    if request.method == "POST":
        action = (request.POST.get("action") or "").strip()

        # JSON ดิบที่มาจากฟอร์ม (hidden input)
        intro_body_raw = request.POST.get("intro_body", "{}")
        sections_raw = request.POST.get("chapter1_json", "[]")

        # แปลงเป็นโครงสร้าง Python ไว้ใช้ต่อ
        intro_json = _safe_parse_json(intro_body_raw, {})
        sections_list = _safe_parse_list(sections_raw, [])

        try:
            # ------------------------ บันทึกข้อมูล ------------------------
            if action == "save":
                if not row:
                    row = Chapter1(user_id=user_pk)

                # เก็บเป็น RAW JSON จากฟอร์มเลย
                # ฝั่ง JS เป็นคนจัด structure: paragraphs / body / items / children ให้เรียบร้อยแล้ว
                row.intro_body = intro_body_raw
                row.sections_json = sections_list
                row.updated_at = timezone.now()
                row.save()

                messages.success(request, "บันทึกข้อมูลบทที่ 1 เรียบร้อยแล้ว")

                db_intro = intro_json
                db_sections = sections_list

            # --------------------- สร้างไฟล์เอกสาร DOCX ---------------------
            elif action == "generate_docx":
                # แปลง intro_body JSON -> ข้อความยาวเดียวด้วย \n\n
                intro_paras = intro_json.get("paragraphs", [])
                intro_text_for_doc = "\n\n".join(
                    p.strip() for p in intro_paras if str(p).strip()
                )

              
                doc = doc_chapter1(intro_text_for_doc, sections_list)

                buf = BytesIO()
                doc.save(buf)
                buf.seek(0)

                return FileResponse(
                    buf,
                    as_attachment=True,
                    filename="chapter1.docx",
                    content_type=(
                        "application/vnd.openxmlformats-"
                        "officedocument.wordprocessingml.document"
                    ),
                )
            else:
                messages.info(request, "ยังไม่รองรับการทำงานนี้")

        except Exception as e:
            messages.error(request, f"เกิดข้อผิดพลาด: {type(e).__name__}: {e}")

        # กลับไปหน้าเดิม พร้อมค่า initial ล่าสุด
        return render(request, "chapter_1.html", {
            "initial": {
                "intro_body_json": db_intro,
                "chapter1_json": db_sections,
            }
        })

    # GET แรกเข้า / reload หน้า
    return render(request, "chapter_1.html", {
        "initial": {
            "intro_body_json": db_intro,
            "chapter1_json": db_sections,
            "intro_body": "",
        }
    })
