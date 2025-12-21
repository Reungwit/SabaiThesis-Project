# man_doc/doc_contents.py

import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.shared import Pt, Cm, Inches
from webdoc.man_doc.doc_function import (
    doc_setup,
    add_center_paragraph,
    add_page_number,
    add_right_paragraph,
    add_left_paragraph,
    add_left_right,
    apply_rest_page_margin
    
)

DEFAULT_CHAPTER_TITLES = {
    1: " บทนำ",
    2: " แนวคิดและทฤษฎีที่เกี่ยวของ",
    3: " วิธีดำเนินการวิจัย",
    4: " ผลการวิจัย",
    5: " สรุปผล อภิปรายผล และข้อเสนอแนะ",
}


def addContentsLine(doc, text, page, level=0):
    """
    เพิ่มบรรทัดสารบัญ:
      - ไม่มีจุดนำสายตา
      - เลขหน้าชิดขวาโดยใช้ tab stop แบบ right-align
    """
    p = doc.add_paragraph()

    # ระยะเยื้องตามระดับหัวข้อ
    if level == 0:
        indent = Cm(0)
    elif level == 1:
        indent = Cm(1.3)
    elif level == "pic":
        indent = Cm(1.0)
    elif level == "tb":
        indent = Cm(1.25)
    else:
        indent = Cm(0)

    p.paragraph_format.left_indent = indent

    # ---------- ตั้งค่า tab stop แบบชิดขวา (ระยะขอบเลขหน้า) ----------
    tab_stops = p.paragraph_format.tab_stops
    right_tab_pos = Cm(15.15)   # ความกว้างเลขหน้าแถบขวา
    tab_stops.add_tab_stop(right_tab_pos, WD_TAB_ALIGNMENT.RIGHT)

    # ---------- เพิ่มข้อความหัวข้อ ----------
    run_left = p.add_run(text)
    run_left.font.size = Pt(16)

    # ---------- เพิ่ม tab + ตัวเลขหน้า (ถ้ามี) ----------
    if page not in ("", None):
        run_tab = p.add_run("\t")      # ← ใส่ tab
        run_page = p.add_run(str(page))
        run_page.font.size = Pt(16)



    


def addSectionTitle(doc, title):
    p = doc.add_paragraph()
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(16)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def generateContentsDoc(toc_entries, figure_entries, table_entries, media_root="",start_page=None):
    """
    รับข้อมูล 3 ชุดจาก view แล้วสร้าง .docx แยกหน้า:
      - สารบัญ
      - สารบัญรูปภาพ
      - สารบัญตาราง
    โดยใช้ page break เมื่อจำนวนบรรทัดเยอะ (แนวคิด "สารบัญ (ต่อ)")
    """
    doc = doc_setup()

    # ========== สารบัญ ==========
    addSectionTitle(doc, "สารบัญ")
    apply_rest_page_margin(doc,1.5)
    line_count = 0
    max_lines_per_page = 18  # ปรับตาม layout จริงของคุณ
    add_right_paragraph(doc,"")
    add_right_paragraph(doc,"")
    add_right_paragraph(doc,"หน้า")
    for entry in toc_entries:
        addContentsLine(
            doc,
            text=entry["text"],
            page=entry.get("page"),
            level=entry.get("level", 0),
        )
        line_count += 1
        if line_count >= max_lines_per_page:
            doc.add_page_break()
            addSectionTitle(doc, "สารบัญ (ต่อ)")
            add_right_paragraph(doc,"")
            add_right_paragraph(doc,"หน้า")
            line_count = 0

    doc.add_page_break()
    

    
    # ========== สารบัญรูปภาพ ==========
    addSectionTitle(doc, "สารบัญรูปภาพ")
    line_count = 0
    add_right_paragraph(doc,"")
    add_left_right(doc, "ภาพที่", "หน้า")
    for fig in figure_entries:
        text = f"{fig.get('pic_no')}  {fig.get('title')}"
        addContentsLine(doc, text=text, page=fig.get("page"), level='pic')
        line_count += 1
        if line_count >= max_lines_per_page:
            doc.add_page_break()
            addSectionTitle(doc, "สารบัญรูปภาพ (ต่อ)")
            add_right_paragraph(doc,"")
            add_left_right(doc, "ภาพที่", "หน้า")
            line_count = 0

    doc.add_page_break()

    # ========== สารบัญตาราง ==========
    addSectionTitle(doc, "สารบัญตาราง")
    line_count = 0
    add_right_paragraph(doc,"")
    add_left_right(doc, "ตารางที่", "หน้า")
    for tb in table_entries:
        text = f"{tb.get('table_no')}  {tb.get('title')}"
        addContentsLine(doc, text=text, page=tb.get("page"), level='tb')
        line_count += 1
        if line_count >= max_lines_per_page:
            doc.add_page_break()
            addSectionTitle(doc, "สารบัญตาราง (ต่อ)")
            add_right_paragraph(doc,"")
            add_left_right(doc, "ตารางที่", "หน้า")
            line_count = 0

    
    add_page_number(doc, start_page=start_page, style='thai')


    output_dir = os.path.join(media_root, "docx")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "contents.docx")
    doc.save(output_path)
    return output_path
