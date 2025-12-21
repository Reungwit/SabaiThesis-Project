# man_views/views_researcher_profile.py

import re
import io
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django_ratelimit.decorators import ratelimit

from webdoc.backend.models import DocResearch
from webdoc.man_doc.doc_researcher import doc_researcher
from webdoc.backend.security import verify_turnstile
from django.conf import settings

def buildContentsEntries(user, page_index_json):
    """
    รวมรายการสำหรับ:
      - สารบัญ (หัวข้อพิเศษ + บท + หัวข้อหลัก)
      - สารบัญรูปภาพ
      - สารบัญตาราง
    """
    # ให้ page_index_json เป็น dict เสมอ (รองรับที่เก็บเป็น string)
    data = normalize_page_index(page_index_json)

    all_data = getChapterDataForUser(user)

    toc_entries = []      # [{level, text, page}, ...]
    figure_entries = []   # [{pic_no, title, page}, ...]
    table_entries = []    # [{table_no, title, page}, ...]

    # ======================================================
    # 1) ส่วนพิเศษก่อนบทที่ 1 (บทคัดย่อ / กิตติฯ / สารบัญต่าง ๆ)
    #    เก็บใน page_index_json["special"]
    # ======================================================
    special = data.get("special", {}) or {}

    special_items = [
        ("บทคัดย่อภาษาไทย",   special.get("th_abstract")),
        ("บทคัดย่อภาษาอังกฤษ", special.get("en_abstract")),
        ("กิตติกรรมประกาศ",   special.get("ack")),
        ("สารบัญ",            special.get("toc")),
        ("สารบัญภาพ",         special.get("fig")),
        ("สารบัญตาราง",       special.get("tb")),
    ]

    for title, page in special_items:
        toc_entries.append(
            {
                "level": 0,                   # ระดับเดียวกับ "บทที่ 1"
                "text": title,
                "page": page if page is not None else "",
            }
        )

    # ======================================================
    # 2) วนทีละบท: บทที่ x + หัวข้อหลัก + รูป + ตาราง
    # ======================================================
    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        chap_data = all_data.get(chap_no, {})
        sections = chap_data.get("sections", [])
        tb_sections = chap_data.get("tables", [])

        # หน้าเริ่มต้นของบทนี้
        start_page = getStartPageForChapter(data, chap_no)
        page_val = start_page if start_page is not None else ""

        # ---------- 2.1 บรรทัดระดับ "บทที่ x ชื่อบท" ----------
        chapter_title = DEFAULT_CHAPTER_TITLES.get(chap_no, f"บทที่ {chap_no}")
        toc_entries.append(
            {
                "level": 0,
                "text": f"บทที่ {chap_no} {chapter_title}",
                "page": page_val,
            }
        )

        # ---------- 2.2 หัวข้อหลักของบท (เลขหัวข้อ + ชื่อหัวข้อ) ----------
        sec_index = 0  # นับลำดับหัวข้อในบทนี้

        for sec in sections:
            title = (sec.get("title") or "").strip()
            if not title:
                continue

            sec_index += 1

            # ถ้า DB มี title_no ใช้ตามนั้นก่อน
            title_no = (sec.get("title_no") or "").strip()
            # ถ้าไม่มี title_no ให้สร้างจาก chap_no + ลำดับหัวข้อ
            if not title_no:
                title_no = f"{chap_no}.{sec_index}"

            display_text = f"{title_no} {title}"

            toc_entries.append(
                {
                    "level": 1,   # หัวข้อรองในสารบัญ (เยื้อง)
                    "text": display_text,
                    "page": page_val,
                }
            )

        # ---------- 2.3 รูปภาพจากทุกระดับใน sections_json ----------
        figure_entries.extend(
            collectPicturesFromSections(sections, chap_no, page_val)
        )

        # ---------- 2.4 ตารางจาก tb_sections_json ----------
        table_entries.extend(
            collectTablesFromTbSections(tb_sections, chap_no, page_val)
        )

    # ======================================================
    # 3) เรียงลำดับรูป / ตารางตามเลขที่
    # ======================================================
    def figureSortKey(fig):
        pic_no = fig.get("pic_no") or ""
        parts = pic_no.split("-")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            return int(parts[0]), int(parts[1])
        return 999, 999

    def tableSortKey(tb):
        tb_no = tb.get("table_no") or ""
        parts = tb_no.split("-")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            return int(parts[0]), int(parts[1])
        return 999, 999

    figure_entries.sort(key=figureSortKey)
    table_entries.sort(key=tableSortKey)

    return toc_entries, figure_entries, table_entries


def parse_researchers(post):
    pattern = re.compile(r"^r(\d+)_name$")
    indices = set()

    # หา index จริงจาก key name
    for key, value in post.items():
        m = pattern.match(key)
        if m and value.strip():
            indices.add(int(m.group(1)))

    researchers = []
    for idx in sorted(indices):
        prefix = f"r{idx}_"

        name = post.get(prefix + "name", "").strip()
        major = post.get(prefix + "major", "").strip()
        address = post.get(prefix + "address", "").strip()
        phone = post.get(prefix + "phone", "").strip()
        email = post.get(prefix + "email", "").strip()

        # education
        edu_raw = post.getlist(f"education_{idx}[]")
        education = [e.strip() for e in edu_raw if e.strip()]

        researchers.append({
            "index": idx,
            "name": name,
            "major": major,
            "address": address,
            "phone": phone,
            "email": email,
            "education": education,
        })

    return researchers


@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)

def researcher_view(request):
    user = request.user

    if request.method == "POST":
        action = request.POST.get("action", "save")

        # ------------- ดึงข้อมูลผู้วิจัยจาก POST -------------
        researchers = parse_researchers(request.POST)
        
        # ตรวจสอบ Turnstile ก่อน
        if not verify_turnstile(request):
            messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
            instance = DocResearch.objects.filter(user=user).first()
            if instance and instance.info_research:
                initial = instance.info_research
            else:
                initial = {"researcher_count": 1, "researchers": [{"index": 1, "name": "", "major": "", "address": "", "phone": "", "email": "", "education": [""]}]}
            return render(request, "researcher.html", {
                "initial": initial,
                "turnstile_site_key": settings.TURNSTILE_SITE_KEY,
                "turnstile_error": 'กรุณายืนยันตัวตนก่อน'
            })

        # ถ้าไม่มีข้อมูลเลย -> error
        if not researchers:
            messages.error(request, "กรุณากรอกข้อมูลผู้วิจัยอย่างน้อย 1 คน")
            return redirect("researcher")

        info_research = {
            "researcher_count": len(researchers),
            "researchers": researchers,
        }

        # ------------- บันทึกลง DB -------------
        DocResearch.objects.update_or_create(
            user=user,
            defaults={"info_research": info_research},
        )

        # ------------- Action -------------
        if action == "save":
            messages.success(request, "บันทึกข้อมูลประวัติผู้วิจัยเรียบร้อยแล้ว")
            return redirect("researcher")

        if action == "generate_docx":
            doc = doc_researcher(researchers)
            buf = io.BytesIO()
            doc.save(buf)
            buf.seek(0)

            response = HttpResponse(
                buf.getvalue(),
                content_type=(
                    "application/vnd.openxmlformats-officedocument."
                    "wordprocessingml.document"
                ),
            )
            response["Content-Disposition"] = (
                'attachment; filename="researcher.docx"'
            )
            return response

    # ------------- GET -------------
    instance = DocResearch.objects.filter(user=user).first()

    if instance and instance.info_research:
        initial = instance.info_research
    else:
        initial = {
            "researcher_count": 1,
            "researchers": [
                {
                    "index": 1,
                    "name": "",
                    "major": "",
                    "address": "",
                    "phone": "",
                    "email": "",
                    "education": [""],
                }
            ],
        }

    return render(
        request,
        "researcher.html",
        {
            "initial": initial,
            "turnstile_site_key": settings.TURNSTILE_SITE_KEY,
        },
    )
