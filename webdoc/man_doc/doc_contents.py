# man_doc/doc_contents.py

import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.shared import Pt, Cm, Inches
from man_doc.doc_function import (
    doc_setup,
    add_center_paragraph,
    add_page_number,
    add_right_paragraph,
    add_left_paragraph,
    add_left_right,
    apply_rest_page_margin,
    apply_thai_run
)
from io import BytesIO

DEFAULT_CHAPTER_TITLES = {
    1: " บทนำ",
    2: " แนวคิดและทฤษฎีที่เกี่ยวของ",
    3: " วิธีดำเนินการวิจัย",
    4: " ผลการวิจัย",
    5: " สรุปผล อภิปรายผล และข้อเสนอแนะ",
}

def addContinuationHeader(doc, title_text, label_left=None, label_right="หน้า"):
    # 1. บรรทัด "สารบัญ (ต่อ)"
    p1 = doc.add_paragraph()
    p1.paragraph_format.page_break_before = True # ขึ้นหน้าใหม่อัตโนมัติ
    p1.paragraph_format.keep_with_next = True    # เกาะติดบรรทัดว่างถัดไป
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run1 = p1.add_run(title_text)
    run1.bold = True
    run1.font.size = Pt(16)
    apply_thai_run(run1)

    # 2. บรรทัดว่าง (ห้ามลืมเกาะติดบรรทัดถัดไป)
    p2 = doc.add_paragraph()
    p2.paragraph_format.keep_with_next = True

    # 3. บรรทัด "ภาพที่ ... หน้า" หรือ "หน้า"
    if label_left:
        table = add_left_right(doc, label_left, label_right)
        # 🟢 แก้ไข: วนลูปเข้าไปตั้งค่า keep_with_next ให้ทุก paragraph ในตาราง
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
    else:
        p3 = add_right_paragraph(doc, label_right)
        # 🟢 กรณีไม่มีด้านซ้าย (เป็น paragraph ธรรมดา) ก็ตั้งค่าได้เลย
        p3.paragraph_format.keep_with_next = True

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
        indent = Cm(1.50)
    elif level == "pic":
        indent = Cm(0.35)
    elif level == "tb":
        indent = Cm(0.40)
    else:
        indent = Cm(0)

    p.paragraph_format.left_indent = indent

    # ---------- ตั้งค่า tab stop แบบชิดขวา (ระยะขอบเลขหน้า) ----------
    tab_stops = p.paragraph_format.tab_stops
    right_tab_pos = Cm(14.50)   # ความกว้างเลขหน้าแถบขวา
    tab_stops.add_tab_stop(right_tab_pos, WD_TAB_ALIGNMENT.RIGHT)

    # ---------- เพิ่มข้อความหัวข้อ ----------
    run_left = p.add_run(text)
    run_left.font.size = Pt(16)
    apply_thai_run(run_left)

    # ---------- เพิ่ม tab + ตัวเลขหน้า (ถ้ามี) ----------
    if page not in ("", None):
        run_tab = p.add_run("\t")      
        run_page = p.add_run(str(page))
        run_page.font.size = Pt(16)
        apply_thai_run(run_page)



def addSectionTitle(doc, title):
    p = doc.add_paragraph()
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(16)
    apply_thai_run(run)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def generateContentsDoc(toc_entries, figure_entries, table_entries, media_root="", start_page=None):
    """
    สร้างไฟล์สารบัญ (.docx) พร้อมระบบจัดการหน้าต่ออัตโนมัติ
    """
    doc = doc_setup()
    max_lines_per_page = 25 # จำนวนบรรทัดสูงสุดต่อหน้า (ปรับตามความเหมาะสม)

    # ========== 1. สารบัญเนื้อหา ==========
    addSectionTitle(doc, "สารบัญ")
    apply_rest_page_margin(doc, top_inch=1.5)

    add_right_paragraph(doc, "หน้า")
    
    line_count = 0
    for entry in toc_entries:
        if line_count >= max_lines_per_page:
            addContinuationHeader(doc, "สารบัญ (ต่อ)", label_right="หน้า")
            line_count = 0
        
        addContentsLine(
            doc,
            text=entry["text"],
            page=entry.get("page"),
            level=entry.get("level", 0),
        )
        line_count += 1

    # ========== 2. สารบัญรูปภาพ ==========
    # ใช้ add_page_break เฉพาะตอนขึ้นหัวข้อใหญ่ใหม่เท่านั้น
    doc.add_page_break() 
    apply_rest_page_margin(doc, top_inch=2.0)
    
    addSectionTitle(doc, "สารบัญรูปภาพ")
    apply_rest_page_margin(doc, top_inch=1.5)
    
    add_left_right(doc, "ภาพที่", "หน้า")
    
    line_count = 0
    for fig in figure_entries:
        if line_count >= max_lines_per_page:
            addContinuationHeader(doc, "สารบัญรูปภาพ (ต่อ)", label_left="ภาพที่", label_right="หน้า")
            line_count = 0
            
        text = f"{fig.get('pic_no')}  {fig.get('title')}"
        addContentsLine(doc, text=text, page=fig.get("page"), level='pic')
        line_count += 1

    # ========== 3. สารบัญตาราง ==========
    doc.add_page_break()
    apply_rest_page_margin(doc, top_inch=2.0)
    
    addSectionTitle(doc, "สารบัญตาราง")
    apply_rest_page_margin(doc, top_inch=1.5)
    
    add_left_right(doc, "ตารางที่", "หน้า")
    
    line_count = 0
    for tb in table_entries:
        if line_count >= max_lines_per_page:
            addContinuationHeader(doc, "สารบัญตาราง (ต่อ)", label_left="ตารางที่", label_right="หน้า")
            line_count = 0
            
        text = f"{tb.get('table_no')}  {tb.get('title')}"
        addContentsLine(doc, text=text, page=tb.get("page"), level='tb')
        line_count += 1

    # ========== การตั้งค่าหน้าและบันทึกไฟล์ (In-Memory) ==========
    add_page_number(doc, start_page=start_page, style='thai')
    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf
