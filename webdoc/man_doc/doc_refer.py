from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from django.http import HttpResponse
import os
import re
from datetime import date, datetime
from man_doc.doc_function import *


# ====== ชื่อเดือนภาษาอังกฤษแบบ Vancouver ======
MONTH_EN = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]


def _parse_ymd(value):
    """
    แปลงค่าที่เป็น date/datetime หรือ string ('YYYY-MM-DD', 'YYYY-MM', 'YYYY')
    → (year, month or None, day or None)
    ถ้า parse ไม่ได้ ให้คืน None
    """
    if not value and value != 0:
        return None

    if isinstance(value, (date, datetime)):
        return value.year, value.month, value.day

    s = str(value).strip()
    if not s:
        return None

    # รูปแบบ 1999-08-15 หรือ 1999/08/15
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", s)
    if m:
        y, mo, d = map(int, m.groups())
        return y, mo, d

    # รูปแบบ 1999-08 หรือ 1999/08
    m = re.match(r"^(\d{4})[-/](\d{1,2})$", s)
    if m:
        y, mo = map(int, m.groups())
        return y, mo, None

    # รูปแบบ 1999
    m = re.match(r"^(\d{4})$", s)
    if m:
        y = int(m.group(1))
        return y, None, None

    return None


def format_date_ymd(value):
    """
    1999-08-15 → '1999 Aug 15'
    1999-08    → '1999 Aug'
    1999       → '1999'
    ถ้าไม่เข้า pattern → คืน string เดิม
    """
    parsed = _parse_ymd(value)
    if not parsed:
        return str(value) if value is not None else ""

    y, m, d = parsed
    if not m:
        return f"{y}"

    mon = MONTH_EN[m] if 1 <= m <= 12 else str(m)
    if d:
        return f"{y} {mon} {int(d)}"
    return f"{y} {mon}"


def format_date_mdy(value):
    """
    2003-07-30 → 'Jul 30, 2003' (ใช้กับ Accessed ของ Website)
    ถ้าไม่เข้า pattern → คืน string เดิม
    """
    parsed = _parse_ymd(value)
    if not parsed:
        return str(value) if value is not None else ""

    y, m, d = parsed
    if not m:
        return f"{y}"

    mon = MONTH_EN[m] if 1 <= m <= 12 else str(m)
    if d:
        return f"{mon} {int(d)}, {y}"
    return f"{mon} {y}"


def format_conference_date(value):
    """
    รองรับทั้ง
      - date/datetime
      - '1995-10-15'    → '1995 Oct 15'
      - '1995-10-15-19' → '1995 Oct 15-19'
      - ถ้าผู้ใช้พิมพ์ตามรูปแบบเองอยู่แล้ว → คืนค่าเดิม
    """
    if isinstance(value, (date, datetime)):
        return format_date_ymd(value)

    if not value and value != 0:
        return ""

    s = str(value).strip()
    if not s:
        return ""

    # รูปแบบ 1995-10-15-19 หรือ 1995/10/15/19
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})[-/](\d{1,2})$", s)
    if m:
        y, mo, d1, d2 = map(int, m.groups())
        mon = MONTH_EN[mo] if 1 <= mo <= 12 else str(mo)
        return f"{y} {mon} {d1}-{d2}"

    # รูปแบบ 1995-10-15
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", s)
    if m:
        y, mo, d = map(int, m.groups())
        mon = MONTH_EN[mo] if 1 <= mo <= 12 else str(mo)
        return f"{y} {mon} {d}"

    # อย่างอื่น (ผู้ใช้พิมพ์เอง) → ใช้ตามเดิม
    return s


def format_authors(authors_list, lang='th'):
    """Helper function to format a list of authors into a string."""
    if not authors_list:
        return 'N.p.' if lang == 'en' else 'ม.ป.ผ.'  # No author
    
    if len(authors_list) == 1:
        return authors_list[0]
    
    # ทั้งอังกฤษและไทยใช้คั่นด้วย comma แบบเดียวกันใน Vancouver
    return ', '.join(authors_list[:-1]) + f', {authors_list[-1]}'


def doc_refer(references):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "TH SarabunPSK"
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "TH SarabunPSK")
    style.font.size = Pt(16)
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.line_spacing = 1.0
    # -------- [เพิ่มโค้ดส่วนนี้] บังคับภาษาไทยให้ Word ตัดคำได้ถูกต้อง --------
    lang = OxmlElement('w:lang')
    lang.set(qn('w:val'), 'th-TH')       # ภาษาหลัก
    lang.set(qn('w:eastAsia'), 'th-TH')  # ภาษาฝั่งเอเชีย
    lang.set(qn('w:bidi'), 'th-TH')      # ภาษาแบบ Complex Script (ไทย)
    style.element.rPr.append(lang)
    # ---------------------------------------------------------------
    
    
    section = doc.sections[0]
    section.top_margin = Inches(2)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1)
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    # กำหนดระยะของ Header/Footer (สำหรับตำแหน่งเลขหน้า)
    # ให้ห่างจากขอบกระดาษ 1 นิ้ว ตามมาตรฐานทั่วไป
    section.header_distance = Inches(1.0) 
    section.footer_distance = Inches(1.0)
    
    head_1 = doc.add_paragraph()
    head_1.alignment = WD_ALIGN_PARAGRAPH.CENTER    
    run = head_1.add_run("บรรณานุกรม")
    run.bold = True              # ตั้งค่าตัวหนาตามคู่มือ
    run.font.size = Pt(20)       # ขนาด 20 พอยต์สำหรับหัวข้อใหญ่
    head_1.runs[0].bold = True
    apply_rest_page_margin(doc, top_inch=1.5)
    doc.add_paragraph("")
    for ref in references:
        ref_type = ref.get('ref_type')
        ref_count = ref.get('ref_count', '')
        lang = ref.get('language', 'th')
        
        p = doc.add_paragraph()

        # 🔹 Hanging indent แบบ Vancouver
        hang = Inches(0.2)
        pf = p.paragraph_format
        pf.left_indent = hang
        pf.first_line_indent = -hang
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)

        text = ""

        # ========= TYPE 1 — Website =========
        if ref_type == '1':
            authors_str = format_authors(ref.get('authors', []), lang)
            title = ref.get('title', 'N.t.' if lang == 'en' else 'ม.ป.ร.')
            url = ref.get('url', '')
            access_raw = ref.get('access_date', '')

            # รูปแบบตามคู่มือ: Accessed Jul 30, 2003.
            access_en = format_date_mdy(access_raw)
            access_th = access_en   # ยึดรูปแบบ Vancouver เดียวกัน

            if lang == 'en':
                text = f"{authors_str}. {title}. Available at: {url}. Accessed {access_en}."
            else:
                text = (
                    f"{authors_str}. [อินเทอร์เน็ต]. {title}. จาก: {url}. "
                    f"[สืบค้นเมื่อวันที่ {access_th}]."
                )

        # ========= TYPE 2 — Book =========
        elif ref_type == '2':
            authors_str = format_authors(ref.get('authors', []), lang)
            title = ref.get('title', '')
            print_count = ref.get('print_count', '')
            city_print = ref.get('city_print', '[ม.ป.ท.]')
            publisher = ref.get('publisher', '[ม.ป.พ.]')
            y_print = ref.get('y_print', '[ม.ป.ป.]')

            if lang == 'en':
                edition_text = f"{print_count} ed. " if print_count else ""
                text = f"{authors_str}. {title}. {edition_text}{city_print}: {publisher}; {y_print}."
            else:
                text = f"{authors_str}. {title}. พิมพ์ครั้งที่ {print_count}. {city_print}: {publisher}; {y_print}."

        # ========= TYPE 3 — Article in Book =========
        elif ref_type == '3':
            article_author = ref.get('article_author', '')
            article_title = ref.get('article_title', '')
            editor = ref.get('editor', '')
            book_title = ref.get('book_title', '')
            city_print = ref.get('city_print', '')
            publisher = ref.get('publisher', '')
            y_print = ref.get('y_print', '')
            pages = ref.get('pages', '')

            if lang == 'en':
                text = (
                    f"{article_author}. {article_title}. In: {editor}, editor. "
                    f"{book_title}. {city_print}: {publisher}; {y_print}. p. {pages}."
                )
            else:
                text = (
                    f"{article_author}. {article_title}. ใน: {editor}, บรรณาธิการ. "
                    f"{book_title}. {city_print}: {publisher}; {y_print}. หน้า {pages}."
                )

        # ========= TYPE 4 — Multimedia =========
        elif ref_type == '4':
            author = ref.get('author', '')
            title = ref.get('title', '')
            format_type = ref.get('format', '')
            city_prod = ref.get('city_prod', '')
            publisher = ref.get('publisher', '')
            y_prod = ref.get('y_prod', '')
            text = f"{author}. {title} [{format_type}]. {city_prod}: {publisher}; {y_prod}."

        # ========= TYPE 5 — Journal Article =========
        elif ref_type == '5':
            author = ref.get('author', '')
            article_title = ref.get('article_title', '')
            journal_name = ref.get('journal_name', '')
            pub_raw = ref.get('pub_date', '')
            vol_issue = ref.get('volume_issue', '')
            pages = ref.get('pages', '')

            # แปลง 1999-08-15 → 1999 Aug 15
            pub_date = format_date_ymd(pub_raw)

            text = (
                f"{author}. {article_title}. "
                f"{journal_name} {pub_date};{vol_issue}:{pages}."
            )

        # ========= TYPE 6 — Database Article =========
        elif ref_type == '6':
            author = ref.get('author', '')
            article_title = ref.get('article_title', '')
            journal_name = ref.get('journal_name', '')
            resource_type = ref.get('resource_type', '[Online Database]')
            db_update_raw = ref.get('db_update_date', '')
            access_raw = ref.get('access_date', '')
            url = ref.get('url', '')

            # ตามคู่มือ: [updated 2003 Jul 30; cited 2003 Jul 30].
            db_update = format_date_ymd(db_update_raw)
            access_van = format_date_ymd(access_raw)

            if lang == 'en':
                text = (
                    f"{author}. {article_title}. {journal_name} [{resource_type}] "
                    f"[updated {db_update}; cited {access_van}]. "
                    f"Available from: {url}"
                )
            else:
                text = (
                    f"{author}. {article_title}. {journal_name} [{resource_type}] "
                    f"[ปรับปรุงเมื่อ {db_update}; อ้างเมื่อ {access_van}]. "
                    f"เข้าถึงได้จาก: {url}"
                )

        # ========= TYPE 7 — Conference Proceedings =========
        elif ref_type == '7':
            editor = ref.get('editor', '')
            title = ref.get('title', '')
            conf_name = ref.get('conference_name', '')
            conf_date_raw = ref.get('conference_date', '')
            conf_loc = ref.get('conference_location', '')
            city_print = ref.get('city_print', '')
            publisher = ref.get('publisher', '')
            y_print = ref.get('y_print', '')

            conf_date = format_conference_date(conf_date_raw)

            if lang == 'en':
                text = (
                    f"{editor}, editor. {title}. Proceedings of the {conf_name}; "
                    f"{conf_date}; {conf_loc}. {city_print}: {publisher}; {y_print}."
                )
            else:
                text = (
                    f"{editor}, บรรณาธิการ. {title}. การประชุม {conf_name}; "
                    f"{conf_date}; {conf_loc}. {city_print}: {publisher}; {y_print}."
                )

        # ========= TYPE 8 — Conference Presentation =========
        elif ref_type == '8':
            presenter = ref.get('presenter', '')
            pres_title = ref.get('presentation_title', '')
            editor = ref.get('editor', '')
            conf_name = ref.get('conference_name', '')
            conf_date_raw = ref.get('conference_date', '')
            conf_loc = ref.get('conference_location', '')
            city_print = ref.get('city_print', '')
            publisher = ref.get('publisher', '')
            y_print = ref.get('y_print', '')
            page = ref.get('page', '')

            conf_date = format_conference_date(conf_date_raw)

            if lang == 'en':
                text = (
                    f"{presenter}. {pres_title}. In: {editor}, editor. {conf_name}; "
                    f"{conf_date}; {conf_loc}. {city_print}: {publisher}; {y_print}. p. {page}."
                )
            else:
                text = (
                    f"{presenter}. {pres_title}. ใน: {editor}, บรรณาธิการ. {conf_name}; "
                    f"{conf_date}; {conf_loc}. {city_print}: {publisher}; {y_print}. หน้า {page}."
                )

        # ========= TYPE 9 — Newspaper =========
        elif ref_type == '9':
            author = ref.get('author', '')
            article_title = ref.get('article_title', '')
            newspaper_name = ref.get('newspaper_name', '')
            pub_raw = ref.get('pub_date', '')
            section = ref.get('section', '')
            page = ref.get('page', '')

            # 1999-08-15 → 1999 Aug 15 (เช่น The Australian 1999 Aug 15;Sect. C:1-2.)
            pub_date = format_date_ymd(pub_raw)

            text = f"{author}. {article_title}. {newspaper_name} {pub_date};{section}:{page}."

        # ====== พิมพ์ลงเอกสาร ======
        if text:
            # [n] + 1 เคาะ → Word จะจัด hanging indent ให้บรรทัดถัดไปตรงเอง
            p.add_run(f"[{ref_count}] ")
            p.add_run(text)

    return doc
