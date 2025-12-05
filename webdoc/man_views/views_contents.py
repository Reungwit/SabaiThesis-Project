# man_views/views_contents.py

import json
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache

from backend.models import (
    DocContents,
    DocChapter1,
    DocChapter2,
    DocChapter3,
    DocChapter4,
    Chapter5,        
)

from man_doc.doc_contents import (
    DEFAULT_CHAPTER_TITLES,
    generateContentsDoc,       # ฟังก์ชันสร้าง .docx ดูข้อ 4
)


CHAPTER_CONFIG = [
    {"chap_no": 1, "model": DocChapter1},
    {"chap_no": 2, "model": DocChapter2},
    {"chap_no": 3, "model": DocChapter3},
    {"chap_no": 4, "model": DocChapter4},
    {"chap_no": 5, "model": Chapter5},
]


def getStartPageForChapter(page_index_json, chap_no):
    data = normalize_page_index(page_index_json)
    chapters = data.get("chapters", [])
    for item in chapters:
        if int(item.get("chap_no", 0)) == int(chap_no):
            return item.get("start_page")
    return None



def buildInitialPageIndex(page_index_json):
    data = normalize_page_index(page_index_json)

    initial = {}

    # ----- special pages -----
    special = data.get("special", {}) or {}

    initial["special_th_abstract_page"] = special.get("th_abstract") or ""
    initial["special_en_abstract_page"] = special.get("en_abstract") or ""
    initial["special_ack_page"]        = special.get("ack") or ""
    initial["special_toc_page"]        = special.get("toc") or ""
    initial["special_fig_page"]        = special.get("fig") or ""
    initial["special_tb_page"]         = special.get("tb") or ""

    # ----- chapter pages -----
    chapters = data.get("chapters", []) or []
    for item in chapters:
        chap_no = int(item.get("chap_no", 0))
        start_page = item.get("start_page") or ""
        initial[f"chap_{chap_no}_start_page"] = start_page

    return initial



def parsePageIndexFromPost(request):
    """
    อ่านค่าหน้าเริ่มต้นจาก POST แล้วคืน dict ในรูปแบบ page_index_json
    เช่น {
      "special": {...},
      "chapters":[{"chap_no":1,"start_page":1}, ... ]
    }
    """

    def parse_int_from_post(name):
        raw = (request.POST.get(name) or "").strip()
        return int(raw) if raw.isdigit() else None

    # ----- special pages -----
    special = {
        "th_abstract": parse_int_from_post("special_th_abstract_page"),
        "en_abstract": parse_int_from_post("special_en_abstract_page"),
        "ack":        parse_int_from_post("special_ack_page"),
        "toc":        parse_int_from_post("special_toc_page"),
        "fig":        parse_int_from_post("special_fig_page"),
        "tb":         parse_int_from_post("special_tb_page"),
    }

    # ----- chapter pages -----
    chapters = []
    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        key = f"chap_{chap_no}_start_page"
        raw_val = (request.POST.get(key) or "").strip()
        start_page = int(raw_val) if raw_val.isdigit() else None
        chapters.append(
            {
                "chap_no": chap_no,
                "start_page": start_page,
            }
        )

    return {
        "special": special,
        "chapters": chapters,
    }



def getChapterDataForUser(user):
    """
    ดึง sections_json / tb_sections_json (ถ้ามี) ของทุกบทสำหรับ user คนนี้
    คืนค่าเป็น dict: {chap_no: {"sections": [...], "tables": [...]} }
    """
    result = {}

    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        Model = cfg["model"]
        obj = Model.objects.filter(user_id=user.user_id).first()
        sections = []
        tb_sections = []

        if obj:
            # ถ้าใช้ JSONField ใน model แล้ว Django จะคืนค่าเป็น Python list/dict
            sections = getattr(obj, "sections_json", None) or []

            # tb_sections_json มีเฉพาะบางบท (เช่น บทที่ 3, 4)
            if hasattr(obj, "tb_sections_json"):
                tb_sections = getattr(obj, "tb_sections_json", None) or []

        result[chap_no] = {
            "sections": sections,
            "tables": tb_sections,
        }

    return result


def collectPicturesFromSections(sections, chap_no, start_page):
    """
    ดึงข้อมูลรูปจากทุกระดับใน sections_json
    รูปแบบข้อมูลรูปที่คืน: [{"chap_no":2, "pic_no":"2-1", "title":"...", "page":10}, ...]
    """
    pictures = []

    def walkNode(node):
        # รูปที่อยู่ใน key "pictures"
        for pic in node.get("pictures", []):
            pictures.append(
                {
                    "chap_no": chap_no,
                    "pic_no": pic.get("pic_no"),
                    "title": pic.get("pic_name") or "",
                    "page": start_page,
                }
            )

        # เดินใน items (เช่นหัวข้อย่อย)
        for item in node.get("items", []):
            walkNode(item)

        # เดินใน children (ระดับย่อย ๆ)
        for child in node.get("children", []):
            walkNode(child)

        # เผื่อมี key อื่นที่เป็น subnodes
        for sub in node.get("subnodes", []):
            walkNode(sub)

    for sec in sections:
        walkNode(sec)

    return pictures


def collectTablesFromTbSections(tb_sections, chap_no, start_page):
    """
    ดึงข้อมูลตารางจาก tb_sections_json
    รูปแบบข้อมูล: [{"chap_no":3,"table_no":"3-1","title":"ตารางสมาชิก", "page":15}, ...]
    """
    tables = []
    for tb in tb_sections:
        tables.append(
            {
                "chap_no": chap_no,
                "table_no": tb.get("table_no"),
                "title": tb.get("caption") or "",
                "page": start_page,
            }
        )
    return tables


def buildContentsEntries(user, page_index_json):
    """
    รวมรายการสำหรับ:
      - สารบัญ (หัวข้อพิเศษ + บท + หัวข้อหลัก)
      - สารบัญรูปภาพ
      - สารบัญตาราง

    ใช้โครงสร้างหน้า:
      data["toc_pages"][key]   : หน้าแต่ละหัวข้อ
      data["fig_pages"][pic_no]: หน้าแต่ละรูป
      data["tb_pages"][tb_no]  : หน้าแต่ละตาราง
    """
    data = normalize_page_index(page_index_json)

    all_data = getChapterDataForUser(user)

    toc_entries = []
    figure_entries = []
    table_entries = []

    toc_pages = data.get("toc_pages", {}) or {}
    fig_pages = data.get("fig_pages", {}) or {}
    tb_pages = data.get("tb_pages", {}) or {}

    # ---------- 1) ส่วนพิเศษก่อนบทที่ 1 ----------
    # key สำหรับ special ให้ตายตัว
    special_keys = [
        ("sp_th_abstract", "บทคัดย่อภาษาไทย"),
        ("sp_en_abstract", "บทคัดย่อภาษาอังกฤษ"),
        ("sp_ack",         "กิตติกรรมประกาศ"),
        ("sp_toc",         "สารบัญ"),
        ("sp_fig",         "สารบัญภาพ"),
        ("sp_tb",          "สารบัญตาราง"),
    ]

    for sp_key, title in special_keys:
        page = toc_pages.get(sp_key, "")
        toc_entries.append(
            {
                "key": sp_key,
                "level": 0,
                "text": title,
                "page": page,
            }
        )

    # ---------- 2) วนแต่ละบท ----------
    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        chap_data = all_data.get(chap_no, {})
        sections = chap_data.get("sections", [])
        tb_sections = chap_data.get("tables", [])

        # 2.1 บรรทัด "บทที่ x ..."
        chapter_title = DEFAULT_CHAPTER_TITLES.get(chap_no, f"บทที่ {chap_no}")
        chap_key = f"chap_{chap_no}"
        page = toc_pages.get(chap_key, "")
        toc_entries.append(
            {
                "key": chap_key,
                "level": 0,
                "text": f"บทที่ {chap_no} {chapter_title}",
                "page": page,
            }
        )

        # 2.2 หัวข้อหลักในบทนั้น
        sec_index = 0
        for sec in sections:
            title = (sec.get("title") or "").strip()
            if not title:
                continue

            sec_index += 1
            title_no = (sec.get("title_no") or "").strip()
            if not title_no:
                title_no = f"{chap_no}.{sec_index}"

            display_text = f"{title_no} {title}"

            # ใช้ title_no เป็น key
            sec_key = f"sec_{title_no.replace('.', '_')}"
            page = toc_pages.get(sec_key, "")

            toc_entries.append(
                {
                    "key": sec_key,
                    "level": 1,
                    "text": display_text,
                    "page": page,
                }
            )

        # 2.3 รูปจากทุกระดับใน sections_json
        pics = collectPicturesFromSections(sections, chap_no, None)
        for p in pics:
            pic_no = p.get("pic_no")
            p["page"] = fig_pages.get(pic_no, "")
        figure_entries.extend(pics)

        # 2.4 ตารางจาก tb_sections_json
        tbs = collectTablesFromTbSections(tb_sections, chap_no, None)
        for t in tbs:
            tb_no = t.get("table_no")
            t["page"] = tb_pages.get(tb_no, "")
        table_entries.extend(tbs)

    # ---------- 3) sort รูป / ตาราง ----------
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



def parse_pages_from_post(request):
    """
    อ่านเลขหน้าจากฟอร์ม
      - หัวข้อในสารบัญ:  name="toc_{key}_page"
      - รูปภาพ:            name="fig_{pic_no}_page"
      - ตาราง:             name="tb_{table_no}_page"
    คืนค่า: toc_pages, fig_pages, tb_pages เป็น dict
    """
    toc_pages = {}
    fig_pages = {}
    tb_pages = {}

    for name, value in request.POST.items():
        val = (value or "").strip()
        if not val or not val.isdigit():
            continue
        page = int(val)

        if name.startswith("toc_") and name.endswith("_page"):
            key = name[4:-5]  # ตัด "toc_" และ "_page"
            toc_pages[key] = page
        elif name.startswith("fig_") and name.endswith("_page"):
            pic_no = name[4:-5]
            fig_pages[pic_no] = page
        elif name.startswith("tb_") and name.endswith("_page"):
            tb_no = name[3:-5]
            tb_pages[tb_no] = page

    return toc_pages, fig_pages, tb_pages




def normalize_page_index(value):
    """
    รับค่าจาก field page_index_json ซึ่งอาจเป็น:
    - dict (กรณีใช้ JSONField)
    - str (กรณีเก็บเป็น TEXT / VARCHAR)
    คืนเป็น dict เสมอ
    """
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return {}
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return {}
    return value or {}


@never_cache
@login_required
def contents_view(request):
    user = request.user

    contents_obj, created = DocContents.objects.get_or_create(
        user_id=user.user_id,
        defaults={"page_index_json": {"chapters": []}},
    )

    # ---- จัดการ POST: save / generate_doc ----
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "get_data":
            initial = buildInitialPageIndex(contents_obj.page_index_json)
            return JsonResponse({"initial": initial})
        if action == "save":
         # อ่านเลขหน้าจากฟอร์ม
            toc_pages, fig_pages, tb_pages = parse_pages_from_post(request)

            data = normalize_page_index(contents_obj.page_index_json)

            # อัปเดต mapping หน้า
            data["toc_pages"] = toc_pages
            data["fig_pages"] = fig_pages
            data["tb_pages"] = tb_pages

            # ถ้าต้องการเก็บหน้า special + chapter แบบสรุปไว้ด้วย
            # ก็สร้างจาก toc_pages ได้ เช่น
            data["special"] = {
                "th_abstract": toc_pages.get("sp_th_abstract"),
                "en_abstract": toc_pages.get("sp_en_abstract"),
                "ack":        toc_pages.get("sp_ack"),
                "toc":        toc_pages.get("sp_toc"),
                "fig":        toc_pages.get("sp_fig"),
                "tb":        toc_pages.get("sp_tb"),
            }
            data["chapters"] = [
                {"chap_no": c["chap_no"],
                 "start_page": toc_pages.get(f"chap_{c['chap_no']}")}
                for c in CHAPTER_CONFIG
            ]

            contents_obj.page_index_json = data
            contents_obj.save()

            messages.success(request, "บันทึกเลขหน้าสารบัญ / รูป / ตาราง เรียบร้อยแล้ว")

        elif action == "generate_doc":
            page_index_json = contents_obj.page_index_json or {}
            toc_entries, fig_entries, table_entries = buildContentsEntries(
                user, page_index_json
            )
            doc_path = generateContentsDoc(
                toc_entries=toc_entries,
                figure_entries=fig_entries,
                table_entries=table_entries,
                media_root=settings.MEDIA_ROOT,
            )
            with open(doc_path, "rb") as f:
                response = HttpResponse(
                    f.read(),
                    content_type=(
                        "application/vnd.openxmlformats-officedocument."
                        "wordprocessingml.document"
                    ),
                )
                response["Content-Disposition"] = (
                    'attachment; filename="contents.docx"'
                )
                return response

    # ---- ตรงนี้จะรันทั้งกรณี GET และหลัง POST เสมอ ----
    page_index_json = contents_obj.page_index_json or {}

    # 1) เตรียม initial + chapters สำหรับ input “หน้าเริ่มต้นของแต่ละบท”
    initial = buildInitialPageIndex(page_index_json)

    chapters = []
    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        chapters.append(
            {
                "no": chap_no,
                "page": initial.get(f"chap_{chap_no}_start_page", ""),
            }
        )

    # 2) ดึงหัวข้อ / รูป / ตาราง เพื่อแสดงในหน้าเว็บ
    toc_entries, fig_entries, table_entries = buildContentsEntries(
    user, contents_obj.page_index_json
)

    headings = []
    for entry in toc_entries:
        headings.append(
        {
            "key": entry.get("key"),
            "title": entry.get("text", ""),
            "page": entry.get("page", ""),
            "is_chapter": entry.get("level", 0) == 0,
        }
    )


    figures = []
    for fig in fig_entries:
        figures.append(
            {
                "pic_no": fig.get("pic_no"),
                "title": fig.get("title", ""),
                "page": fig.get("page"),
            }
        )

    tables = []
    for tb in table_entries:
        tables.append(
            {
                "table_no": tb.get("table_no"),
                "caption": tb.get("title", ""),
                "page": tb.get("page"),
            }
        )

    context = {
        "initial": initial,
        "chapters": chapters,
        "headings": headings,
        "figures": figures,
        "tables": tables,
    }
    return render(request, "contents.html", context)
