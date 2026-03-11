from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from man_doc.doc_function import *
import os
from django.conf import settings

# หน้าปกไทย
def doc_cover_th(project_name_th, project_name_en,
                 author1_th, author2_th,
                 author1_en, author2_en,
                 academic_year_be, dep_th):

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "TH SarabunPSK"
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "TH SarabunPSK")
    style.font.size = Pt(16)
    style.font.bold = True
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
    # ตั้งค่าขอบกระดาษสำหรับหน้าปก (มาตรฐาน 1.5 นิ้ว สำหรับบน/ซ้าย)
    section = doc.sections[0]
    section.top_margin = Cm(3.81)     # 1.5 นิ้ว
    section.bottom_margin = Cm(2.54)  # 1.0 นิ้ว
    section.left_margin = Cm(2.54)    # 1.0 นิ้ว
    section.right_margin = Cm(2.54)   # 1.0 นิ้ว
    # บังคับขนาดกระดาษให้เป็น A4 เสมอ (ป้องกันพรินเตอร์ย่อ/ขยายผิดสัดส่วน)
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    width_in_inches = 5 / 2.54  # 5 cm to inches
    height_in_inches = 5 / 2.54

    logo_path = os.path.join(settings.BASE_DIR, 'static', 'img', 'kmutnb_logo_cover.png')

    # แทรกรูปภาพ
    doc.add_picture(logo_path, width=Inches(width_in_inches), height=Inches(height_in_inches))
    last_paragraph = doc.paragraphs[-1]
    last_paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    # เนื้อความหน้าปก (คงไว้ในไฟล์นี้)
    doc.add_paragraph("").alignment = 1
    title = doc.add_paragraph(project_name_th)
    title.alignment = 1
    doc.add_paragraph(project_name_en).alignment = 1

    doc.add_paragraph("\n\n\n\n")
    doc.add_paragraph(f" {author1_th}").alignment = 1
    doc.add_paragraph(f" {author2_th}").alignment = 1
    doc.add_paragraph("\n\n\n\n")
    doc.add_paragraph("ปริญญานิพนธ์นี้เป็นส่วนหนึ่งของการศึกษาตามหลักสูตรอุตสาหกรรมศาสตรบัณฑิต").alignment = 1
    doc.add_paragraph("สาขาวิชาเทคโนโลยีสารสนเทศ ภาควิชาเทคโนโลยีสารสนเทศ").alignment = 1
    doc.add_paragraph(f"{dep_th}").alignment = 1
    doc.add_paragraph("มหาวิทยาลัยเทคโนโลยีพระจอมเกล้าพระนครเหนือ").alignment = 1
    doc.add_paragraph(f"ปีการศึกษา {academic_year_be}").alignment = 1
    doc.add_paragraph("ลิขสิทธิ์ของมหาวิทยาลัยเทคโนโลยีพระจอมเกล้าพระนครเหนือ").alignment = 1

    return doc

# หน้าปกรอง (ไทย)
def doc_cover_sec(project_name_th, project_name_en,
                  author1_th, author2_th,
                  author1_en, author2_en,
                  academic_year, dep_th):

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
    # ตั้งค่าขอบกระดาษสำหรับหน้าปก (มาตรฐาน 1.5 นิ้ว สำหรับบน/ซ้าย)
    section = doc.sections[0]
    section.top_margin = Cm(3.81)     # 1.5 นิ้ว
    section.bottom_margin = Cm(2.54)  # 1.0 นิ้ว
    section.left_margin = Cm(3.81)    # 1.5 นิ้ว (เผื่อเย็บเล่ม)
    section.right_margin = Cm(2.54)   # 1.0 นิ้ว
    # บังคับขนาดกระดาษให้เป็น A4 เสมอ (ป้องกันพรินเตอร์ย่อ/ขยายผิดสัดส่วน)
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    
    doc.add_paragraph("").alignment = 1
    title = doc.add_paragraph(project_name_th)
    title.alignment = 1
    doc.add_paragraph(project_name_en).alignment = 1

    doc.add_paragraph("\n\n\n\n\n\n")
    doc.add_paragraph(f" {author1_th}").alignment = 1
    doc.add_paragraph(f" {author2_th}").alignment = 1
    doc.add_paragraph("\n\n\n\n\n\n\n")
    doc.add_paragraph("ปริญญานิพนธ์นี้เป็นส่วนหนึ่งของการศึกษาตามหลักสูตรอุตสาหกรรมศาสตรบัณฑิต").alignment = 1
    doc.add_paragraph("สาขาวิชาเทคโนโลยีสารสนเทศ ภาควิชาเทคโนโลยีสารสนเทศ").alignment = 1
    doc.add_paragraph(f"{dep_th}").alignment = 1
    doc.add_paragraph("มหาวิทยาลัยเทคโนโลยีพระจอมเกล้าพระนครเหนือ").alignment = 1
    doc.add_paragraph(f"ปีการศึกษา {academic_year}").alignment = 1
    doc.add_paragraph("ลิขสิทธิ์ของมหาวิทยาลัยเทคโนโลยีพระจอมเกล้าพระนครเหนือ").alignment = 1

    return doc

# หน้าปกภาษาอังกฤษ
def doc_cover_en(project_name_th, project_name_en,
                 author1_th, author2_th,
                 author1_en, author2_en,
                 academic_year, dep_en):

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
    
    
    # ตั้งค่าขอบกระดาษสำหรับหน้าปก (มาตรฐาน 1.5 นิ้ว สำหรับบน/ซ้าย)
    section = doc.sections[0]
    section.top_margin = Cm(3.81)     # 1.5 นิ้ว
    section.bottom_margin = Cm(2.54)  # 1.0 นิ้ว
    section.left_margin = Cm(3.81)    # 1.5 นิ้ว (เผื่อเย็บเล่ม)
    section.right_margin = Cm(2.54)   # 1.0 นิ้ว
    # บังคับขนาดกระดาษให้เป็น A4 เสมอ (ป้องกันพรินเตอร์ย่อ/ขยายผิดสัดส่วน)
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    # แปลงเป็นตัวพิมพ์ใหญ่ทั้งหมด (และใช้ or "" เพื่อป้องกัน Error กรณีเป็น None)
    project_en_upper = (project_name_en or "").upper()
    author1_en_upper = (author1_en or "").upper()
    author2_en_upper = (author2_en or "").upper()

    title = doc.add_paragraph(project_en_upper)
    title.alignment = 1

    doc.add_paragraph("\n\n\n\n\n\n\n\n")
    
    # ใส่ตัวแปรที่แปลงเป็นพิมพ์ใหญ่แล้วลงไป
    doc.add_paragraph(f"{author1_en_upper} ").alignment = 1
    doc.add_paragraph(f"{author2_en_upper}").alignment = 1
    
    doc.add_paragraph("\n\n\n\n\n\n\n\n")
    doc.add_paragraph("PROJECT REPORT SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENTS").alignment = 1
    doc.add_paragraph("FOR THE BACHELOR’S DEGREE OF INDUSTRIAL TECHNOLOGY").alignment = 1
    doc.add_paragraph("PROGRAM IN INFORMATION TECHNOLOGY").alignment = 1
    doc.add_paragraph("DEPARTMENT OF INFORMATION TECHNOLOGY").alignment = 1
    doc.add_paragraph(f"{dep_en}").alignment = 1
    doc.add_paragraph("KING MONGKUT'S UNIVERSITY OF TECHNOLOGY NORTH BANGKOK").alignment = 1

    # แปลงปี พ.ศ. → ค.ศ. (ถ้าใส่มาเป็น พ.ศ.)
    try:
        academic_year_int = int(academic_year)
        gregorian_year = academic_year_int - 543
        doc.add_paragraph(f"ACADEMIC YEAR {gregorian_year}").alignment = 1
    except:
        doc.add_paragraph("ACADEMIC YEAR (____)").alignment = 1

    doc.add_paragraph("COPYRIGHT OF KING MONGKUT'S UNIVERSITY OF TECHNOLOGY NORTH BANGKOK").alignment = 1

    return doc




