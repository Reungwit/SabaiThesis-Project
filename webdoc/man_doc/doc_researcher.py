
from docx import Document
from typing import List, Dict, Any
from docx.shared import Pt, Cm,Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


from man_doc.doc_function import (
    doc_setup,
    add_center_paragraph,
    add_page_number,
    apply_rest_page_margin,
)

FONT_NAME = "TH SarabunPSK"
BASE_PT = 16


def _add_info_line(doc, label: str, value: str):
    """
    เพิ่ม 1 บรรทัดลักษณะ:  label \t :  value
    โดยใช้ tab stop ทำให้ตำแหน่ง : อยู่แนวเดียวกันเสมอ
    """
    p = doc.add_paragraph()
    fmt = p.paragraph_format

    # ตั้ง tab stop ให้เหมือนกันทุกบรรทัด (ตำแหน่งของ :)
    fmt.tab_stops.add_tab_stop(Cm(4.0))  # ปรับระยะตามที่ต้องการได้

    # label
    run_label = p.add_run(label)
    run_label.font.name = FONT_NAME
    run_label.font.size = Pt(BASE_PT)

    # tab ไปตำแหน่ง :
    run_tab = p.add_run("\t")
    run_tab.font.name = FONT_NAME
    run_tab.font.size = Pt(BASE_PT)

    # ":" + เว้น 2 ช่อง + ข้อความ
    text_value = ":  " + (value or "")
    run_val = p.add_run(text_value)
    run_val.font.name = FONT_NAME
    run_val.font.size = Pt(BASE_PT)


def _add_info_line_value_only(doc, value: str):
    """
    ใช้สำหรับบรรทัดการศึกษาเพิ่มเติม
    ให้ข้อความเริ่มใต้คอลัมน์ value เหมือนบรรทัดแรกของการศึกษา
    ไม่มี label และไม่มี :
    """
    p = doc.add_paragraph()
    fmt = p.paragraph_format
    fmt.tab_stops.add_tab_stop(Cm(4.0))

    # ข้ามคอลัมน์ label ด้วย tab แล้วพิมพ์ข้อความในคอลัมน์ value
    # (ไม่มี :)
    run_tab = p.add_run("\t")
    run_tab.font.name = FONT_NAME
    run_tab.font.size = Pt(BASE_PT)

    run_val = p.add_run("   " + (value or ""))  # เว้นเล็กน้อยให้ตรงคอลัมน์
    run_val.font.name = FONT_NAME
    run_val.font.size = Pt(BASE_PT)


def doc_researcher(researchers: List[Dict[str, Any]]):
    doc = Document()

    # กำหนดรูปแบบฟอนต์สำหรับเอกสาร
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

    # ✅ ใช้ first section แบบปลอดภัย (กัน edge-case)
    section = doc.sections[0] if getattr(doc, "sections", None) and len(doc.sections) > 0 \
              else doc.add_section(WD_SECTION.NEW_PAGE)

    section.top_margin    = Inches(1.5)  # กำหนด margin หน้าแรก
    section.bottom_margin = Inches(1)
    section.left_margin   = Inches(1.5)
    section.right_margin  = Inches(1)
    # บังคับขนาดกระดาษให้เป็น A4 เสมอ (ป้องกันพรินเตอร์ย่อ/ขยายผิดสัดส่วน)
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    # กำหนดระยะของ Header/Footer (สำหรับตำแหน่งเลขหน้า)
    # ให้ห่างจากขอบกระดาษ 1 นิ้ว ตามมาตรฐานทั่วไป
    section.header_distance = Inches(1.0) 
    section.footer_distance = Inches(1.0)
    
    # หัวเรื่องหน้า
    add_center_paragraph(doc, "ประวัติผู้วิจัย", bold=True, font_size=20)
    add_center_paragraph(doc,"")
    for idx, r in enumerate(researchers, start=1):
        # ถ้ามีหลายคน ใส่หัว "ผู้วิจัยคนที่ x"
        if len(researchers) > 1:
            title_p = doc.add_paragraph()
            run = title_p.add_run(f"")
            run.bold = True
            run.font.name = FONT_NAME
            run.font.size = Pt(18)

        _add_info_line(doc, "ชื่อ", r.get("name", ""))
        _add_info_line(doc, "สาขาวิชา", r.get("major", ""))
        _add_info_line(doc, "ที่อยู่ปัจจุบัน", r.get("address", ""))
        _add_info_line(doc, "เบอร์โทรศัพท์", r.get("phone", ""))
        _add_info_line(doc, "อีเมล", r.get("email", ""))

        # การศึกษา (หลายบรรทัด)
        edu_list = [e for e in r.get("education", []) if e]
        if edu_list:
            # บรรทัดแรกมี label + :
            _add_info_line(doc, "การศึกษา", edu_list[0])
            # บรรทัดถัดไปไม่มี label/:
            for more in edu_list[1:]:
                _add_info_line_value_only(doc, more)

       # ----------- เพิ่มการแยกหน้า 1 คน = 1 หน้า -----------
        if idx < len(researchers):
            doc.add_page_break()
            add_center_paragraph(doc, "ประวัติผู้วิจัย", bold=True, font_size=20)
    
    return doc
