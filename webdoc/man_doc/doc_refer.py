from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH


def format_authors(authors_list, lang='th'):
    if not authors_list:
        return 'N.p.' if lang == 'en' else 'ม.ป.ผ.'
    if len(authors_list) == 1:
        return authors_list[0]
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

    section = doc.sections[0]
    section.top_margin = Inches(2)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1)

    head = doc.add_paragraph("บรรณานุกรม")
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    head.runs[0].bold = True

    # ====== LOOP ทุกรายการอ้างอิง ======
    for ref in references:

        ref_type = ref.get("ref_type")
        ref_count = ref.get("ref_count")
        lang = ref.get("language", "th")

        # ✔ สร้าง paragraph ใหม่ทุกครั้ง
        p = doc.add_paragraph()

        # ✔ Hanging indent ตาม Vancouver
        hang = Inches(0.2)
        pf = p.paragraph_format
        pf.left_indent = hang
        pf.first_line_indent = -hang
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)

        text = ""  # เตรียมตัวแปรเดียว ปลอดภัย

        # ========= TYPE 1 — Website =========
        if ref_type == "1":
            authors_str = format_authors(ref.get('authors', []), lang)
            title = ref.get("title", "")
            url = ref.get("url", "")
            access_date = ref.get("access_date", "")
            if lang == "en":
                text = f"{authors_str}. {title}. Available at: {url}. Accessed {access_date}."
            else:
                text = f"{authors_str}. [อินเทอร์เน็ต]. {title}. จาก: {url}. [สืบค้นเมื่อวันที่ {access_date}]."

        # ========= TYPE 2 — Book =========
        elif ref_type == "2":
            authors_str = format_authors(ref.get('authors', []), lang)
            title = ref.get("title", "")
            print_count = ref.get("print_count", "")
            city_print = ref.get("city_print", "[ม.ป.ท.]")
            publisher = ref.get("publisher", "[ม.ป.พ.]")
            y_print = ref.get("y_print", "[ม.ป.ป.]")

            if lang == "en":
                edition = f"{print_count} ed. " if print_count else ""
                text = f"{authors_str}. {title}. {edition}{city_print}: {publisher}; {y_print}."
            else:
                text = f"{authors_str}. {title}. พิมพ์ครั้งที่ {print_count}. {city_print}: {publisher}; {y_print}."

        # ========= TYPE 3 — Article in Book =========
        elif ref_type == "3":
            article_author = ref.get("article_author", "")
            article_title = ref.get("article_title", "")
            editor = ref.get("editor", "")
            book_title = ref.get("book_title", "")
            city_print = ref.get("city_print", "")
            publisher = ref.get("publisher", "")
            y_print = ref.get("y_print", "")
            pages = ref.get("pages", "")

            if lang == "en":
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
        elif ref_type == "4":
            author = ref.get("author", "")
            title = ref.get("title", "")
            format_type = ref.get("format", "")
            city = ref.get("city_prod", "")
            publisher = ref.get("publisher", "")
            y = ref.get("y_prod", "")
            text = f"{author}. {title} [{format_type}]. {city}: {publisher}; {y}."

        # ========= TYPE 5 — Journal Article (Vancouver 100%) =========
        elif ref_type == "5":
            author = ref.get("author", "")
            article_title = ref.get("article_title", "")
            journal = ref.get("journal_name", "")
            pub_date = ref.get("pub_date", "")
            vol_issue = ref.get("volume_issue", "")
            pages = ref.get("pages", "")

            text = (
                f"{author}. {article_title}. "
                f"{journal} {pub_date};{vol_issue}:{pages}."
            )

        # ========= TYPE 6 — Database Article =========
        elif ref_type == "6":
            author = ref.get("author", "")
            article = ref.get("article_title", "")
            journal = ref.get("journal_name", "")
            resource = ref.get("resource_type", "[Online Database]")
            updated = ref.get("db_update_date", "")
            cited = ref.get("access_date", "")
            url = ref.get("url", "")

            if lang == "en":
                text = (
                    f"{author}. {article}. {journal} [{resource}] "
                    f"[updated {updated}; cited {cited}]. Available from: {url}"
                )
            else:
                text = (
                    f"{author}. {article}. {journal} [{resource}] "
                    f"[ปรับปรุงเมื่อ {updated}; อ้างเมื่อ {cited}]. เข้าถึงได้จาก: {url}"
                )

        # ========= TYPE 7 — Proceedings =========
        elif ref_type == "7":
            editor = ref.get("editor", "")
            title = ref.get("title", "")
            conf = ref.get("conference_name", "")
            date = ref.get("conference_date", "")
            loc = ref.get("conference_location", "")
            city = ref.get("city_print", "")
            pub = ref.get("publisher", "")
            year = ref.get("y_print", "")

            if lang == "en":
                text = (
                    f"{editor}, editor. {title}. Proceedings of the {conf}; "
                    f"{date}; {loc}. {city}: {pub}; {year}."
                )
            else:
                text = (
                    f"{editor}, บรรณาธิการ. {title}. การประชุม {conf}; "
                    f"{date}; {loc}. {city}: {pub}; {year}."
                )

        # ========= TYPE 8 — Conference Presentation =========
        elif ref_type == "8":
            pres = ref.get("presenter", "")
            title = ref.get("presentation_title", "")
            editor = ref.get("editor", "")
            conf = ref.get("conference_name", "")
            date = ref.get("conference_date", "")
            loc = ref.get("conference_location", "")
            city = ref.get("city_print", "")
            pub = ref.get("publisher", "")
            year = ref.get("y_print", "")
            page = ref.get("page", "")

            if lang == "en":
                text = (
                    f"{pres}. {title}. In: {editor}, editor. {conf}; "
                    f"{date}; {loc}. {city}: {pub}; {year}. p. {page}."
                )
            else:
                text = (
                    f"{pres}. {title}. ใน: {editor}, บรรณาธิการ. {conf}; "
                    f"{date}; {loc}. {city}: {pub}; {year}. หน้า {page}."
                )

        # ========= TYPE 9 — Newspaper =========
        elif ref_type == "9":
            author = ref.get("author", "")
            article = ref.get("article_title", "")
            paper = ref.get("newspaper_name", "")
            pub_date = ref.get("pub_date", "")
            section = ref.get("section", "")
            page = ref.get("page", "")
            text = f"{author}. {article}. {paper} {pub_date};{section}:{page}."

        # ========= ใส่ลงเอกสาร =========
        if text:
            p.add_run(f"[{ref_count}] ")
            p.add_run(text)

    return doc
