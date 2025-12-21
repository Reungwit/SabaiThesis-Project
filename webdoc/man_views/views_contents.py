# man_views/views_contents.py

import json
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django_ratelimit.decorators import ratelimit

from webdoc.backend.security import verify_turnstile
from django.conf import settings as django_settings

from webdoc.backend.models import (
    DocContents,
    DocChapter1,
    DocChapter2,
    DocChapter3,
    DocChapter4,
    Chapter5,        
)

from webdoc.man_doc.doc_contents import (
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


# ==========================================
# 1. Helper Functions (สำหรับเรียกใช้จาก View บทต่างๆ)
# ==========================================

def get_specific_chapter_start_page(user, chap_no):
    contents_obj = DocContents.objects.filter(user_id=user.user_id).first()
    if not contents_obj or not contents_obj.page_index_json:
        return ""
    data = normalize_page_index(contents_obj.page_index_json)
    
    # 1. Toc pages
    toc_pages = data.get("toc_pages", {})
    val = toc_pages.get(f"chap_{chap_no}")
    if val is not None and str(val).strip() != "":
        return val

    # 2. Chapters list
    chapters = data.get("chapters", [])
    for c in chapters:
        if int(c.get("chap_no", 0)) == int(chap_no):
            return c.get("start_page", "")
    return ""

def save_specific_chapter_start_page(user, chap_no, new_start_page):
    contents_obj, created = DocContents.objects.get_or_create(
        user_id=user.user_id,
        defaults={"page_index_json": {"chapters": []}}
    )
    data = normalize_page_index(contents_obj.page_index_json)
    
    if "toc_pages" not in data: data["toc_pages"] = {}
    if "chapters" not in data: data["chapters"] = []
    
    # [แก้ไข] ไม่บังคับ int() แล้ว เก็บเป็น string ได้เลย
    val_str = str(new_start_page).strip() if new_start_page else ""
    
    # พยายามแปลงเป็น int ถ้าทำได้ (เพื่อให้ JSON ดูสวย) แต่ถ้าไม่ได้ก็เก็บ string
    if val_str.isdigit():
        final_val = int(val_str)
    else:
        final_val = val_str if val_str else None # เก็บ "ก" หรือ "A" ได้แล้ว

    # Update toc_pages
    data["toc_pages"][f"chap_{chap_no}"] = final_val
    
    # Update chapters list
    found = False
    for c in data["chapters"]:
        if int(c.get("chap_no", 0)) == int(chap_no):
            c["start_page"] = final_val
            found = True
            break
    
    if not found:
        data["chapters"].append({
            "chap_no": int(chap_no),
            "start_page": final_val
        })
        
    contents_obj.page_index_json = data
    contents_obj.save()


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
    special = data.get("special", {}) or {}

    initial["special_th_abstract_page"] = special.get("th_abstract") or ""
    initial["special_en_abstract_page"] = special.get("en_abstract") or ""
    initial["special_ack_page"]        = special.get("ack") or ""
    initial["special_toc_page"]        = special.get("toc") or ""
    initial["special_fig_page"]        = special.get("fig") or ""
    initial["special_tb_page"]         = special.get("tb") or ""

    chapters = data.get("chapters", []) or []
    for item in chapters:
        chap_no = int(item.get("chap_no", 0))
        # [แก้ไข] แสดงค่าออกมาตรงๆ ไม่ต้องกลัว error
        start_page = item.get("start_page")
        if start_page is None: start_page = ""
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
    result = {}
    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        Model = cfg["model"]
        obj = Model.objects.filter(user_id=user.user_id).first()
        sections = getattr(obj, "sections_json", None) or []
        tb_sections = getattr(obj, "tb_sections_json", None) or [] if hasattr(obj, "tb_sections_json") else []
        result[chap_no] = {"sections": sections, "tables": tb_sections}
    return result


def collectPicturesFromSections(sections, chap_no, start_page):
    pictures = []
    def walkNode(node):
        for pic in node.get("pictures", []):
            pictures.append({
                "chap_no": chap_no, "pic_no": pic.get("pic_no"),
                "title": pic.get("pic_name") or "", "page": start_page
            })
        for item in node.get("items", []): walkNode(item)
        for child in node.get("children", []): walkNode(child)
        for sub in node.get("subnodes", []): walkNode(sub)
    for sec in sections: walkNode(sec)
    return pictures


def collectTablesFromTbSections(tb_sections, chap_no, start_page):
    tables = []
    for tb in tb_sections:
        tables.append({
            "chap_no": chap_no, "table_no": tb.get("table_no"),
            "title": tb.get("caption") or "", "page": start_page
        })
    return tables


def buildContentsEntries(user, page_index_json):
    data = normalize_page_index(page_index_json)
    all_data = getChapterDataForUser(user)
    
    toc_entries = []
    figure_entries = []
    table_entries = []

    toc_pages = data.get("toc_pages", {}) or {}
    fig_pages = data.get("fig_pages", {}) or {}
    tb_pages = data.get("tb_pages", {}) or {}

    special_keys = [
        ("sp_th_abstract", "บทคัดย่อภาษาไทย (ควรกำหนดหน้าเริ่มต้นด้วย 'ข')"),
        ("sp_en_abstract", "บทคัดย่อภาษาอังกฤษ"),
        ("sp_ack",         "กิตติกรรมประกาศ"),
        ("sp_toc",         "สารบัญ (กำหนดหน้าเริ่มต้น)"),
        ("sp_fig",         "สารบัญภาพ"),
        ("sp_tb",          "สารบัญตาราง"),
    ]
    for sp_key, title in special_keys:
        page = toc_pages.get(sp_key, "")
        toc_entries.append({"key": sp_key, "level": 0, "text": title, "page": page})

    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        chap_data = all_data.get(chap_no, {})
        sections = chap_data.get("sections", [])
        tb_sections = chap_data.get("tables", [])

        chapter_title = DEFAULT_CHAPTER_TITLES.get(chap_no, f"บทที่ {chap_no}")
        chap_key = f"chap_{chap_no}"
        page = toc_pages.get(chap_key, "")
        toc_entries.append({"key": chap_key, "level": 0, "text": f"บทที่ {chap_no}  {chapter_title}", "page": page})

        sec_index = 0
        for sec in sections:
            title = (sec.get("title") or "").strip()
            if not title: continue
            sec_index += 1
            title_no = (sec.get("title_no") or "").strip()
            if not title_no: title_no = f"{chap_no}.{sec_index}"
            display_text = f"{title_no}  {title}"
            sec_key = f"sec_{title_no.replace('.', '_')}"
            page = toc_pages.get(sec_key, "")
            toc_entries.append({"key": sec_key, "level": 1, "text": display_text, "page": page})

        pics = collectPicturesFromSections(sections, chap_no, None)
        for p in pics:
            p["page"] = fig_pages.get(p["pic_no"], "")
        figure_entries.extend(pics)

        tbs = collectTablesFromTbSections(tb_sections, chap_no, None)
        for t in tbs:
            t["page"] = tb_pages.get(t["table_no"], "")
        table_entries.extend(tbs)

    def figureSortKey(fig):
        parts = (fig.get("pic_no") or "").split("-")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit(): return int(parts[0]), int(parts[1])
        return 999, 999
    def tableSortKey(tb):
        parts = (tb.get("table_no") or "").split("-")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit(): return int(parts[0]), int(parts[1])
        return 999, 999

    figure_entries.sort(key=figureSortKey)
    table_entries.sort(key=tableSortKey)

    return toc_entries, figure_entries, table_entries


def parse_pages_from_post(request):
    toc_pages = {}
    fig_pages = {}
    tb_pages = {}

    for name, value in request.POST.items():
        val = (value or "").strip()
        if not val:
            continue
            
        if val.isdigit():
            page_val = int(val)
        else:
            page_val = val

        if name.startswith("toc_") and name.endswith("_page"):
            key = name[4:-5]
            toc_pages[key] = page_val
        elif name.startswith("fig_") and name.endswith("_page"):
            pic_no = name[4:-5]
            fig_pages[pic_no] = page_val
        elif name.startswith("tb_") and name.endswith("_page"):
            tb_no = name[3:-5]
            tb_pages[tb_no] = page_val

    return toc_pages, fig_pages, tb_pages




def normalize_page_index(value):
    if isinstance(value, str):
        value = value.strip()
        if not value: return {}
        try: return json.loads(value)
        except json.JSONDecodeError: return {}
    return value or {}


@never_cache
@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)

def contents_view(request):
    user = request.user
    contents_obj, created = DocContents.objects.get_or_create(
        user_id=user.user_id,
        defaults={"page_index_json": {"chapters": []}},
    )

    if request.method == "POST":
        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     page_index_json = contents_obj.page_index_json or {}
        #     initial = buildInitialPageIndex(page_index_json)
        #     chapters = []
        #     for cfg in CHAPTER_CONFIG:
        #         chap_no = cfg["chap_no"]
        #         chapters.append({"no": chap_no, "page": initial.get(f"chap_{chap_no}_start_page", "")})
        #     toc_entries, fig_entries, table_entries = buildContentsEntries(user, contents_obj.page_index_json)
        #     headings = []
        #     for entry in toc_entries:
        #         headings.append({"key": entry.get("key"), "title": entry.get("text", ""), "page": entry.get("page", ""), "is_chapter": entry.get("level", 0) == 0})
        #     figures = [{"pic_no": fig.get("pic_no"), "title": fig.get("title", ""), "page": fig.get("page")} for fig in fig_entries]
        #     tables = [{"table_no": tb.get("table_no"), "caption": tb.get("title", ""), "page": tb.get("page")} for tb in table_entries]
        #     return render(request, "contents.html", {
        #         "initial": initial, "chapters": chapters, "headings": headings, "figures": figures, "tables": tables,
        #         "turnstile_site_key": django_settings.TURNSTILE_SITE_KEY,
        #         "turnstile_error": 'กรุณายืนยันตัวตนก่อน'
        #     })
        
        action = request.POST.get("action")

        if action == "get_data":
            initial = buildInitialPageIndex(contents_obj.page_index_json)
            return JsonResponse({"initial": initial})
            
        if action == "save":
            # 1. อ่านข้อมูล (ตอนนี้รับ string ได้แล้ว)
            toc_form, fig_form, tb_form = parse_pages_from_post(request)

            data = normalize_page_index(contents_obj.page_index_json)
            
            if "toc_pages" not in data: data["toc_pages"] = {}
            if "fig_pages" not in data: data["fig_pages"] = {}
            if "tb_pages" not in data:  data["tb_pages"] = {}
            if "special" not in data:   data["special"] = {}
            if "chapters" not in data:  data["chapters"] = []

            # 2. Merge ข้อมูล
            data["toc_pages"].update(toc_form)
            data["fig_pages"].update(fig_form)
            data["tb_pages"].update(tb_form)

            # 3. Update Special Pages
            special_map = [
                ("sp_th_abstract", "th_abstract"),
                ("sp_en_abstract", "en_abstract"),
                ("sp_ack", "ack"),
                ("sp_toc", "toc"),
                ("sp_fig", "fig"),
                ("sp_tb", "tb"),
            ]
            for toc_key, special_key in special_map:
                if toc_key in toc_form:
                    data["special"][special_key] = toc_form[toc_key]

            # 4. Update Chapters List (รองรับ string)
            existing_chap_map = {c.get("chap_no"): c.get("start_page") for c in data.get("chapters", [])}
            new_chapters_list = []
            for cfg in CHAPTER_CONFIG:
                c_no = cfg["chap_no"]
                chap_key = f"chap_{c_no}"
                
                if chap_key in toc_form:
                    new_page = toc_form[chap_key]
                else:
                    new_page = existing_chap_map.get(c_no)

                new_chapters_list.append({
                    "chap_no": c_no,
                    "start_page": new_page
                })
            
            data["chapters"] = new_chapters_list

            contents_obj.page_index_json = data
            contents_obj.save()
            messages.success(request, "บันทึกข้อมูลสารบัญเรียบร้อยแล้ว")

        elif action == "generate_doc":
            page_index_json = contents_obj.page_index_json or {}
            # 1. ดึงข้อมูลรายการต่างๆ (เหมือนเดิม)
            toc_entries, fig_entries, table_entries = buildContentsEntries(
                user, page_index_json
            )

            # 2. [เพิ่ม] ดึงเลขหน้าเริ่มต้นของ "สารบัญ" จาก JSON
            # ข้อมูลถูกเก็บใน special -> toc
            data = normalize_page_index(page_index_json)
            start_page_val = data.get("special", {}).get("toc", "")

            # 3. [แก้ไข] ส่ง start_page เข้าไปในฟังก์ชัน
            doc_path = generateContentsDoc(
                toc_entries=toc_entries,
                figure_entries=fig_entries,
                table_entries=table_entries,
                media_root=settings.MEDIA_ROOT,
                start_page=start_page_val  # <--- เพิ่มบรรทัดนี้สำคัญมาก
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

    # GET
    page_index_json = contents_obj.page_index_json or {}
    initial = buildInitialPageIndex(page_index_json)
    chapters = []
    for cfg in CHAPTER_CONFIG:
        chap_no = cfg["chap_no"]
        chapters.append({"no": chap_no, "page": initial.get(f"chap_{chap_no}_start_page", "")})

    toc_entries, fig_entries, table_entries = buildContentsEntries(user, contents_obj.page_index_json)

    headings = []
    for entry in toc_entries:
        headings.append({
            "key": entry.get("key"), "title": entry.get("text", ""),
            "page": entry.get("page", ""), "is_chapter": entry.get("level", 0) == 0,
        })
    figures = []
    for fig in fig_entries:
        figures.append({"pic_no": fig.get("pic_no"), "title": fig.get("title", ""), "page": fig.get("page")})
    tables = []
    for tb in table_entries:
        tables.append({"table_no": tb.get("table_no"), "caption": tb.get("title", ""), "page": tb.get("page")})

    context = {
        "initial": initial, "chapters": chapters,
        "headings": headings, "figures": figures, "tables": tables,
        "turnstile_site_key": django_settings.TURNSTILE_SITE_KEY,
    }
    return render(request, "contents.html", context)