from __future__ import annotations
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH 
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Pt, Cm, Inches
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_BREAK # เหมือนกด Ctrl + Enter ใน Word
from docx.enum.section import WD_SECTION
from pythainlp.tokenize import word_tokenize #ใช้ตัดคำ
from docx.table import _Cell
from docx.text.paragraph import Paragraph
from docx.document import Document as DocxDocument
from typing import Any, Dict, Iterable, List, Tuple, Optional
import json
import os,re
from django.core.files.storage import default_storage, FileSystemStorage
from django.conf import settings

def doc_setup():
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
    
    #  ใช้ first section แบบปลอดภัย (กัน edge-case)
    section = doc.sections[0] if getattr(doc, "sections", None) and len(doc.sections) > 0 \
              else doc.add_section(WD_SECTION.NEW_PAGE)

    # บังคับขนาดกระดาษให้เป็น A4 เสมอ (ป้องกันพรินเตอร์ย่อ/ขยายผิดสัดส่วน)
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    
    section.top_margin    = Inches(2.0)  # กำหนด margin หน้าแรก
    section.bottom_margin = Inches(1)
    section.left_margin   = Inches(1.5)
    section.right_margin  = Inches(1)

    # กำหนดระยะของ Header/Footer (สำหรับตำแหน่งเลขหน้า)
    # ให้ห่างจากขอบกระดาษ 1 นิ้ว ตามมาตรฐานทั่วไป
    section.header_distance = Inches(1.0) 
    section.footer_distance = Inches(1.0)
    return doc

def apply_thai_run(run):
    """ฟังก์ชันบังคับให้ ข้อความ(Run) เป็นภาษาไทย 100% เพื่อให้ Word ตัดคำเนียนๆ"""
    run.font.name = "TH SarabunPSK"
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    # บังคับฟอนต์ให้รองรับ Complex Script (ภาษาไทย)
    rFonts.set(qn('w:ascii'), 'TH SarabunPSK')
    rFonts.set(qn('w:hAnsi'), 'TH SarabunPSK')
    rFonts.set(qn('w:eastAsia'), 'TH SarabunPSK')
    rFonts.set(qn('w:cs'), 'TH SarabunPSK') 
    
def add_center_paragraph(doc, text, bold=False, font_size=16):
    p = doc.add_paragraph()
    r = p.add_run(text or "")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r.bold = bool(bold)
    r.font.size = Pt(font_size)
    apply_thai_run(r)
    return p

def add_left_paragraph(doc, text, bold=False):
    p = doc.add_paragraph()
    r = p.add_run(text or "")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r.bold = bool(bold)
    apply_thai_run(r)
    return p

def add_right_paragraph(doc, text, bold=False):
    p = doc.add_paragraph()
    r = p.add_run(text or "")
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r.bold = bool(bold)
    apply_thai_run(r)
    return p

def add_left_right(doc, left_text, right_text):
    table = doc.add_table(rows=1, cols=2)
    table.autofit = True

    # คอลัมน์ซ้าย
    left_cell = table.rows[0].cells[0]
    p_left = left_cell.add_paragraph()
    p_left.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_left.add_run(left_text)

    # คอลัมน์ขวา
    right_cell = table.rows[0].cells[1]
    p_right = right_cell.add_paragraph()
    p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_right.add_run(right_text)

    return table


def add_paragraph_indent(doc, text, bold=False, custom_tap: float = 0.0):
    p = doc.add_paragraph()
    r = p.add_run(text or "")
    r.bold = bool(bold)
    p.paragraph_format.first_line_indent = Cm(custom_tap if custom_tap else 1.00)
    return p


def apply_rest_page_margin(doc: Document, top_inch: float = 1.5):
    """ปรับ top margin ของหน้าถัดไป (ต่อเนื่อง ไม่ขึ้นหน้าใหม่)"""
    sec = doc.add_section(WD_SECTION.CONTINUOUS)
    base = doc.sections[0]
    sec.top_margin = Inches(top_inch)
    sec.bottom_margin = base.bottom_margin
    sec.left_margin = base.left_margin
    sec.right_margin = base.right_margin

def set_thai_distributed(paragraph):
        p_pr = paragraph._p.get_or_add_pPr()
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "thaiDistribute")
        p_pr.append(jc)

#------------------ ฟังก์ชันการตัดคำ แบบกำหนดระยะตัดคำเอง โดยใช้ pythaitnp-----------
# def add_wrapped_paragraph(
#     p_or_doc,
#     text: str,
#     n: int,
#     disth: bool = False,
#     extap: bool = False,
#     tap: bool = False,
#     custom_tap: float = 0.0,
#     bold: bool = False,
# ):
#     """
#     สร้าง/เพิ่มข้อความที่ถูกตัดคำลงใน paragraph หรือ document/cell
#     - disth=True ใช้ thaiDistribute (เหมาะกับภาษาไทย)
#     - bold=True ทำให้ข้อความทั้งหมดในย่อหน้านี้เป็นตัวหนา
#     """

#     def set_thai_distributed(paragraph):
#         p_pr = paragraph._p.get_or_add_pPr()
#         jc = OxmlElement("w:jc")
#         jc.set(qn("w:val"), "thaiDistribute")
#         p_pr.append(jc)

#     # เตรียมบรรทัดจากการตัดคำไทย
#     text = text or ""
#     lines = []
#     for paragraph in text.split("\n"):
#         words = word_tokenize(paragraph.strip(), engine="newmm") #attacut / newmm
#         line = ""
#         for word in words:
#             if len(line + word) <= n:
#                 line += word
#             else:
#                 if line.strip():
#                     lines.append(line.strip())
#                 line = word
#         if line:
#             lines.append(line.strip())

#     # ตรวจชนิดปลายทาง
#     if isinstance(p_or_doc, (DocxDocument, _Cell)):
#         p = p_or_doc.add_paragraph()
#     elif isinstance(p_or_doc, Paragraph):
#         p = p_or_doc
#     else:
#         raise TypeError("Argument must be Document, _Cell, or Paragraph")

#     # เพิ่มข้อความลง paragraph
#     for idx, l in enumerate(lines):
#         # นับจำนวนแท็บต้นบรรทัด แล้วลบออกก่อนพิมพ์
#         tab_count = len(l) - len(l.lstrip("\t"))
#         l = l.lstrip("\t")

#         # ใส่แท็บตามจำนวน (ไม่ต้องหนา)
#         for _ in range(tab_count):
#             p.add_run().add_tab()

#         # ใส่ข้อความจริง (หนาเมื่อ bold=True)
#         if l.strip():
#             r = p.add_run(l)
#             if bold:
#                 r.bold = True

#         # ขึ้นบรรทัดใหม่ถ้ายังไม่ใช่บรรทัดสุดท้าย
#         if idx < len(lines) - 1:
#             p.add_run().add_break()


#     #ตัดข้อความที่ล้นหน้าไปยังหน้าถัดไปทั้งหมดเลย
#     p.paragraph_format.keep_together = False
    
#     # ห้ามฉีก ระหว่าง ตัวเองกับเพื่อนคนถัดไป
#     p.paragraph_format.keep_with_next = True
    
#    # ควบคุมไม่ให้มีบรรทัดเดียวหลุดไปอยู่หน้าอื่น
#     p.paragraph_format.widow_control = True

#     if disth:
#         set_thai_distributed(p)
#     else:
#         p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

#     # ย่อบรรทัดแรก
#     if extap:
#         p.paragraph_format.first_line_indent = Cm(1.80)
#     elif tap:
#         p.paragraph_format.first_line_indent = Cm(1.00)
#     elif custom_tap:
#         p.paragraph_format.first_line_indent = Cm(custom_tap)

#     return p


def add_wrapped_paragraph(
    p_or_doc,
    text: str,
    n: int = None,      # เปลี่ยนเป็น Optional: ถ้าใส่เลขจะตัดเอง ถ้าไม่ใส่จะใช้ Word ตัด
    disth: bool = False,
    extap: bool = False,
    tap: bool = False,
    custom_tap: float = 0.0,
    bold: bool = False,
):
    """
    ฟังก์ชันเดียวที่รองรับทั้งการตัดคำเอง (Manual) และอัตโนมัติ (Auto)
    - หากระบุ n: จะใช้ PyThaiNLP ตัดคำตามจำนวนตัวอักษร n และใส่ Line Break
    - หากไม่ระบุ n: จะทำความสะอาดข้อความและปล่อยให้ Word จัดหน้าอัตโนมัติ
    """
    
   # 1. ตรวจสอบชนิดปลายทางและเตรียม Paragraph
    if isinstance(p_or_doc, (DocxDocument, _Cell)):
        p = p_or_doc.add_paragraph()
    elif isinstance(p_or_doc, Paragraph):
        p = p_or_doc
    else:
        raise TypeError("Argument must be Document, _Cell, or Paragraph")

    # 2. ทำความสะอาดข้อมูล (Data Cleaning) - ใช้กับทุกกรณี
    text = (text or "").replace("\r\n", " ").replace("\n", " ")
    clean_text = re.sub(r'\s+', ' ', text).strip()

    # --- กรณีที่ 1: มีการระบุค่า n (ตัดคำเองด้วย PyThaiNLP) ---
    if n and n > 0:
        words = word_tokenize(clean_text, engine="newmm")
        lines = []
        line = ""
        
        for word in words:
            if len(line + word) <= n:
                line += word
            else:
                if line.strip():
                    lines.append(line.strip())
                line = word
        if line:
            lines.append(line.strip())

        for idx, l in enumerate(lines):
            # จัดการเรื่อง Tab (ถ้ามีในบรรทัดที่ตัดแล้ว)
            tab_count = len(l) - len(l.lstrip("\t"))
            l_clean = l.lstrip("\t")
            
            for _ in range(tab_count):
                p.add_run().add_tab()

            if l_clean.strip():
                r = p.add_run(l_clean)
                if bold: r.bold = True
                apply_thai_run(r)
            # ใส่ Break ยกเว้นบรรทัดสุดท้าย
            if idx < len(lines) - 1:
                p.add_run().add_break()
        
        # ตั้งค่า Format เบื้องต้นสำหรับกรณีตัดคำเอง
        p.paragraph_format.keep_together = True
        p.paragraph_format.keep_with_next = False
        p.widow_control = True

    # --- กรณีที่ 2: ไม่ระบุค่า n (ให้ Word ตัดคำอัตโนมัติ) ---
    else:
        # ทำความสะอาดข้อความ ลบ Newline และช่องว่างซ้ำซ้อน
        clean_text = text.replace("\r\n", " ").replace("\n", " ")
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
        
        r = p.add_run(clean_text)
        if bold: r.bold = True
        
        #เรียกใช้ฟังก์ชันบังคับภาษาไทย
        apply_thai_run(r)
        # ตั้งค่า Format สำหรับการไหลของข้อความอัตโนมัติ
        p.paragraph_format.keep_together = True
        p.paragraph_format.keep_with_next = False
        p.widow_control = True

    # --- ส่วนที่ใช้ร่วมกัน (Common Formatting) ---
    
    # 2. การจัดแนว (Alignment)
    if disth:
        set_thai_distributed(p)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # 3. การย่อหน้า (Indentation)
    pf = p.paragraph_format
    pf.widow_control = True # ป้องกันบรรทัดเดียวหลุดไปหน้าอื่น
    
    if extap:
        pf.first_line_indent = Cm(1.80)
    elif tap:
        pf.first_line_indent = Cm(1.00)
    elif custom_tap:
        pf.first_line_indent = Cm(custom_tap)

    return p



def add_body_paragraph_style_1(doc: Document, text: str,disth: bool = False) -> None:
    """
    (ฟังก์ชันกลาง) สไตล์เนื้อหา: ย่อหน้า 1.85 ซม.
    """
    p = add_wrapped_paragraph(doc, text, disth=True, custom_tap=1.85)



def add_section_heading_level1_style_1(doc: Document, title_no: str, title: str) -> None:
    """
    (ฟังก์ชันกลาง) สไตล์หัวข้อระดับ 1: หนา, ไม่ย่อหน้า, ห่าง 1pt
    """
    text = two_spaces_join(t(title_no), t(title)) # (ต้อง import two_spaces_join)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    r.bold = True
    pf = p.paragraph_format
    # บังคับให้บรรทัดในย่อหน้านี้ "ต้องอยู่หน้าเดียวกัน" ให้ได้มากที่สุด
    pf.keep_together = True 
    # ให้ย่อหน้านี้ติดกับหัวข้อหรือย่อหน้าถัดไป (ไม่ใช้เด็ดขาด)
    pf.keep_with_next = False
    pf.widow_control = True # ป้องกันบรรทัดเดียวหลุดไปหน้าอื่น
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(1)
    pf.space_after = Pt(0)

def add_section_heading_level2_plus_style_1(doc: Document, title_no: str, title: str) -> None:
    """
    (ฟังก์ชันกลาง) สไตล์หัวข้อระดับ 2+: ไม่หนา ย่อ 0.75, ห่าง 0pt
    """
    text = two_spaces_join(t(title_no), t(title))
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = False
    pf = p.paragraph_format
    # บังคับให้บรรทัดในย่อหน้านี้ "ต้องอยู่หน้าเดียวกัน" ให้ได้มากที่สุด
    pf.keep_together = True 
    # ให้ย่อหน้านี้ติดกับหัวข้อหรือย่อหน้าถัดไป (ไม่ใช้เด็ดขาด)
    pf.keep_with_next = False
    pf.widow_control = True # ป้องกันบรรทัดเดียวหลุดไปหน้าอื่น
    pf.first_line_indent = Cm(0.75)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

# wrapped_paragraph for 0.75 tap
def add_intro_caption_paragraph(doc: Document, text: str) -> None:
    add_wrapped_paragraph(doc, text, n=85, custom_tap=0.75,disth=True)
# wrapped_paragraph for 0.75 tap and pic table
def add_paragraph_pix_table(doc: Document, text: str) -> None:
    add_wrapped_paragraph(doc, text, n=85, custom_tap=0.75,disth=True)


def add_page_break(doc, top_margin_inch=1.5):
    """
    แทรก Page Break แล้วกำหนดขอบกระดาษด้านบนของหน้าถัดไป
    เรียกใช้ add_page_break(doc)
        
    """
    # doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # เพิ่ม section break แบบเริ่มหน้าถัดไป
    new_section = doc.add_section(WD_SECTION.NEW_PAGE)
    # ตั้งค่า margin เฉพาะ section นี้
    new_section.top_margin = Inches(top_margin_inch)
    
    

from django.core.files.storage import default_storage
# ฟังก์ชัน ดึงรูปจาก local และ cloud
def get_image_stream(pinfo, media_root=""):
    """
    [Local-First Logic] 
    1. เช็คในเครื่อง (MEDIA_ROOT) ก่อน
    2. ถ้าไม่เจอค่อยดึงจาก Cloud Storage (GCS)
    """
    image_name = pinfo.get("pic_path") or pinfo.get("path")
    if not image_name:
        return None

    # --- 1. ตรวจสอบในเครื่อง (Local) ---
    # ใช้ media_root ที่ส่งมาจาก view หรือใช้ค่ามาตรฐานจาก settings
    root = media_root or settings.MEDIA_ROOT 
    local_full_path = os.path.join(root, image_name)

    if os.path.exists(local_full_path):
        try:
            with open(local_full_path, 'rb') as f:
                # คืนค่าเป็น BytesIO เพื่อให้ python-docx ใช้งานได้เหมือนกันทั้งสองแหล่ง
                return BytesIO(f.read())
        except Exception as e:
            print(f"Local file read error: {e}")

    # --- 2. ตรวจสอบใน Cloud (Fallback) ---
    try:
        if default_storage.exists(image_name):
            with default_storage.open(image_name, 'rb') as f:
                return BytesIO(f.read())
    except Exception as e:
        print(f"Cloud fetch error: {e}")
    
    return None


# นำเข้า Model บทที่ 2, 3, 4
from backend.models import DocChapter2, DocChapter3, DocChapter4 

def get_all_pic_paths(data_any):
    """ดึง pic_path ทั้งหมดจากโครงสร้าง JSON"""
    paths = []
    data = json.loads(data_any) if isinstance(data_any, str) else data_any
    if isinstance(data, dict):
        for pinfo in data.get("pictures", []):
            path = pinfo.get("pic_path") or pinfo.get("path")
            if path: paths.append(path)
        for key in ["items", "subnodes", "children"]:
            for item in data.get(key, []):
                paths.extend(get_all_pic_paths(item))
    elif isinstance(data, list):
        for item in data:
            paths.extend(get_all_pic_paths(item))
    return list(set(paths))

def is_path_used_in_db(file_path, current_user, current_chapter_no):
    """ตรวจสอบว่ารูปนี้ถูกใช้ในบทอื่นหรือโดย User อื่นหรือไม่"""
    check_configs = [
        (2, DocChapter2, ['intro_body', 'sections_json']),
        (3, DocChapter3, ['intro_body', 'sections_json', 'tb_sections_json']),
        (4, DocChapter4, ['intro_body', 'sections_json', 'tb_sections_json'])
    ]

    for chap_no, model, fields in check_configs:
        queryset = model.objects.all()
        if chap_no == current_chapter_no:
            queryset = queryset.exclude(user=current_user)
            
        for record in queryset.values_list(*fields):
            for content in record:
                if content:
                    # แปลง content เป็น string และตรวจสอบว่ามี path นี้อยู่จริงแบบเป็นก้อนเดียว
                    # ใช้ "..." เพื่อให้แน่ใจว่าเป็น path ที่อยู่ใน JSON string
                    if f'"{file_path}"' in json.dumps(content):
                        return True
    return False

def cleanup_orphaned_images(old_jsons, new_jsons, user, chapter_no):
    """เปรียบเทียบรูปและลบออกจากทั้ง Cloud และ Local"""
    old_paths = set()
    for o in old_jsons: 
        if o: old_paths.update(get_all_pic_paths(o))
    
    new_paths = set()
    for n in new_jsons: 
        if n: new_paths.update(get_all_pic_paths(n))
    
    deleted_paths = old_paths - new_paths
    
    for path in deleted_paths:
        # ถ้าไม่มีใครใช้ไฟล์นี้แล้ว
        if not is_path_used_in_db(path, user, chapter_no):
            
            # --- 1. ลบออกจาก Google Cloud (GCS) ---
            if default_storage.exists(path):
                try:
                    default_storage.delete(path)
                    print(f"[CLEANUP] Deleted {path} from Cloud")
                except Exception as e:
                    print(f"[ERROR] Cloud Delete failed: {e}")

            # --- 2. ลบออกจากเครื่อง Local (ใช้ os module เพื่อความชัวร์) ---
            # จัดการเรื่อง slash ให้ถูกต้องตาม OS (Windows/Linux)
            clean_path = path.replace('/', os.sep).replace('\\', os.sep)
            local_full_path = os.path.join(settings.MEDIA_ROOT, clean_path)

            if os.path.exists(local_full_path):
                try:
                    os.remove(local_full_path)
                    print(f"[CLEANUP] Deleted {local_full_path} from Local Disk")
                except Exception as e:
                    print(f"[ERROR] Local Delete failed: {e}")

def add_page_number(doc, start_page=None, style='decimal'):
    """
    เพิ่มหมายเลขหน้าให้กับทุกหน้าในเอกสาร
    """
    def thai_letter_to_index(char):
        if not char: return None
        s = str(char).strip()
        if s.isdigit(): return int(s)
        
        thai_chars = "กขคงจฉชซฌญฎฏฐฑฒณดตถทธนบปผฝพฟภมยรลวศษสหฬอฮ"
        
        if s in thai_chars:
            return thai_chars.index(s) + 1
        
        # เผื่อกรณี user เผลอกรอก ฃ หรือ ฅ มาจริงๆ ให้ map ไปหาตัวใกล้เคียงแทน
        if s == 'ฃ': return 2 # ให้เท่ากับ ข
        if s == 'ฅ': return 3 # ให้เท่ากับ ค
            
        return None

    # คำนวณ index เริ่มต้นเตรียมไว้
    start_idx = thai_letter_to_index(start_page)

    for i, section in enumerate(doc.sections):
        
        # --- (ส่วนจัดการ Header/Footer เหมือนเดิม) ---
        if style == 'thai':
            container = section.footer
            alignment = WD_ALIGN_PARAGRAPH.CENTER
            fmt_type = 'thaiLetters'
            if section.header:
                section.header.is_linked_to_previous = False
                for p_tmp in section.header.paragraphs: p_tmp.text = ""
        else:
            container = section.header
            alignment = WD_ALIGN_PARAGRAPH.RIGHT
            fmt_type = 'decimal'
            if section.footer:
                section.footer.is_linked_to_previous = False
                for p_tmp in section.footer.paragraphs: p_tmp.text = ""

        if not container.paragraphs:
            p = container.add_paragraph()
        else:
            p = container.paragraphs[0]
            p.text = "" 

        p.alignment = alignment

        # สร้าง Run + Font
        run = p.add_run()
        run.font.name = "TH SarabunPSK"
        run.font.size = Pt(16)
        r = run._element
        rPr = r.get_or_add_rPr()
        rPr.rFonts.set(qn("w:eastAsia"), "TH SarabunPSK")

        # สร้าง Field {PAGE}
        fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
        instrText = OxmlElement('w:instrText'); instrText.text = "PAGE"
        fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
        run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2)

        # --- (ส่วนกำหนดเลขหน้า) ---
        sectPr = section._sectPr
        pgNumType = sectPr.find(qn('w:pgNumType'))
        
        if pgNumType is None:
            pgNumType = OxmlElement('w:pgNumType')
            sectPr.append(pgNumType)
        
        pgNumType.set(qn('w:fmt'), fmt_type)
        
        # เฉพาะ Section แรก ให้กำหนดเลขเริ่มต้น (ถ้ามี)
        if i == 0:
            if start_idx is not None:
                pgNumType.set(qn('w:start'), str(start_idx))
        else:
            # Section อื่นลบ w:start ทิ้งเพื่อให้รันต่อเนื่อง
            if qn('w:start') in pgNumType.attrib:
                del pgNumType.attrib[qn('w:start')]
            
# -------------------------ฟังก์ชัน จัดการรูป---------------------
# ===================== utils =====================

def t(v: Any) -> str:
    return (v or "").strip() if isinstance(v, str) else ""

def as_list(v: Any) -> list:
    return v if isinstance(v, list) else []

def resolve_image_path(p: Dict[str, Any], media_root: str) -> str | None:
    """คืน absolute path ของรูป รองรับ pic_path / pic_url (/media/...)"""
    rel = t(p.get("pic_path"))
    if rel:
        rel = rel.replace("\\", "/").lstrip("/")
        abs_path = os.path.join(media_root or "", rel)
        abs_path = abs_path.replace("\\", os.sep)
        if os.path.isfile(abs_path):
            return abs_path
    url = t(p.get("pic_url"))
    if url:
        url = url.replace("\\", "/").lstrip("/")
        if url.lower().startswith("media/"):
            url = url[6:]
        abs_path = os.path.join(media_root or "", url).replace("\\", os.sep)
        if os.path.isfile(abs_path):
            return abs_path
    return None

def two_spaces_join(a: str, b: str) -> str:
    """เชื่อมข้อความด้วย '  ' (2 ช่องว่าง)"""
    a = t(a); b = t(b)
    if not a: return b
    if not b: return a
    return f"{a}  {b}"

# ===================== body paragraph =====================

def _reset_center_paragraph(p):
    """(ฟังก์ชันกลาง) จัดกึ่งกลางจริงและกัน indent จาก Normal style"""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.first_line_indent = Cm(0)
    return pf

# --- 1. ฟังก์ชันที่แก้ไข (รับ chapter_no) ---

from io import BytesIO
from docx.shared import Cm, Pt
from docx.oxml.ns import qn

def add_picture_box_with_caption(
    doc: Document,
    image_data: Any,  # เปลี่ยนจาก abs_path: str เป็น image_data เพื่อรับ BytesIO
    *,
    pic_name: str = "",
    chapter_no: int,
    run_no: int,
    width_cm: float = 5.8,
    height_cm: float = 4.8,
) -> None:
    """
    (ฟังก์ชันกลาง) วางรูปจาก Stream, จัดกึ่งกลาง และใส่แคปชัน
    รองรับทั้ง Path (Local) และ BytesIO (Cloud Stream)
    """
    if not image_data:
        return

    # 1. สร้างย่อหน้าสำหรับรูปภาพ
    p_img = doc.add_paragraph()
    _reset_center_paragraph(p_img) # ตรวจสอบว่าฟังก์ชันนี้มีอยู่ใน doc_function.py

    try:
        run_img = p_img.add_run()
        # run.add_picture รองรับการใส่ BytesIO (Stream) ได้โดยตรง
        run_img.add_picture(image_data, width=Cm(width_cm), height=Cm(height_cm))
    except Exception as e:
        print(f"Error adding picture to doc: {e}")
        return

    # ระยะก่อน/หลังรูป
    pf = p_img.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(4)

    # 2. สร้างแคปชันใต้รูป
    cap = doc.add_paragraph()
    _reset_center_paragraph(cap)
    cap.paragraph_format.space_before = Pt(0)
    cap.paragraph_format.space_after = Pt(6)

    # ฟอนต์ที่ใช้ (อ้างอิงจากบทที่ 4)
    font_name = "TH SarabunPSK"
    base_pt = 16

    # 🔹 ทำตัวหนาเฉพาะ "ภาพที่ x-y"
    prefix = f"ภาพที่ {chapter_no}-{run_no}"
    r1 = cap.add_run(prefix + "  ")   # มี 2 ช่องว่างคั่น
    r1.bold = True
    r1.font.name = font_name
    r1._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    r1.font.size = Pt(base_pt)

    # 🔹 ชื่อรูป (pic_name) เป็นตัวบาง
    if pic_name:
        r2 = cap.add_run(pic_name)
        r2.bold = False
        r2.font.name = font_name
        r2._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
        r2.font.size = Pt(base_pt)



# =============== เดินต้นไม้หัวข้อย่อย ===============
def walk_item_tree(
    doc: Document, section_no: str, nodes: List[Dict[str, Any]], *,
    chapter_no: int, media_root: str, pic_counter: List[int], seen_pics: set[str],
    heading_func: callable, body_func: callable, caption_func: callable | None = None,
):
    if not isinstance(nodes, list): return
    caption_func = caption_func or body_func

    for i, node in enumerate(nodes):
        current_no = f"{section_no}.{i+1}" if section_no else f"{i+1}"
        title = t((node or {}).get("text"))
        paras = [t(x) for x in as_list((node or {}).get("paragraphs")) if t(x)]

        # --- ส่วนหัวข้อ ---
        if current_no or title:
            heading_func(doc, current_no, title)

        # --- ส่วนเนื้อหา (Paragraphs) ---
        for s in paras:
            body_func(doc, s)

        # --- ส่วนรูปภาพ (ใช้ get_image_stream สำหรับ Cloud) ---
        for pinfo in as_list((node or {}).get("pictures")):
            # 1. ดึงข้อมูลรูปภาพเป็น Stream (BytesIO) จาก Storage
            img_stream = get_image_stream(pinfo)
            
            # 2. ตรวจสอบชื่อไฟล์เพื่อป้องกันรูปซ้ำ (ใช้ pic_path/path เป็น Key แทน abs_path)
            pic_key = pinfo.get("pic_path") or pinfo.get("path")
            
            if not img_stream or pic_key in seen_pics: 
                continue
            
            seen_pics.add(pic_key)
            pic_counter[0] += 1

            # 3. ส่ง img_stream เข้าฟังก์ชันวาดรูปกลาง
            add_picture_box_with_caption(
                doc, 
                img_stream, 
                pic_name=t(pinfo.get("pic_name")),
                chapter_no=chapter_no, 
                run_no=pic_counter[0],
            )
            
            # --- คำอธิบายใต้รูป ---
            for cap in as_list(pinfo.get("captions")):
                s = t(cap)
                if s: caption_func(doc, s)

        # --- Recursion สำหรับลูก (Children) ใน Tree ---
        walk_item_tree(
            doc, current_no, as_list((node or {}).get("children")),
            chapter_no=chapter_no, media_root=media_root,
            pic_counter=pic_counter, seen_pics=seen_pics,
            heading_func=heading_func, body_func=body_func, caption_func=caption_func,
        )







# =================== NEW: mapped heading / thai alpha level-5 ===================

THAI_ALPHA = [
    "ก","ข","ค","ง","จ","ฉ","ช","ซ","ฌ","ญ",
    "ฎ","ฏ","ฐ","ฑ","ฒ","ณ","ด","ต","ถ","ท",
    "ธ","น","บ","ป","ผ","ฝ","พ","ฟ","ภ","ม",
    "ย","ร","ล","ว","ศ","ษ","ส","ห","ฬ","อ","ฮ"
]

def level_inside_chapter_py(number: str) -> int:
    """
    แปลง '2.1'→1, '2.1.1'→2, '2.1.1.1'→3, '2.1.1.1.1'→4
    คือ 'นับระดับหลังเลขบท' ให้ขั้นต่ำเป็น 1
    """
    s = str(number or "").strip()
    if not s:
        return 1
    parts = s.split(".")
    if len(parts) <= 1:
        return 1
    return max(1, len(parts) - 1)

def last_index_from_number_py(number: str) -> int:
    """
    คืนค่าตัวเลขท้ายสุดของหัวข้อ เช่น '2.1.1.3' -> 3
    หากหาไม่ได้ คืน 1
    """
    try:
        parts = str(number).split(".")
        tail = parts[-1] if parts else "1"
        return int(tail) if tail.isdigit() else 1
    except Exception:
        return 1

def add_section_heading_tap(doc, section_no: str = "", title: str = "",
                            left_cm: float = 0.0, bold: bool = False,
                            space_before_pt: int = 0, space_after_pt: int = 0,
                            use_thai_distribute: bool = False):
    """
    สร้างหัวข้อด้วยการกำหนดระยะเยื้องซ้าย (ซม.) และกำหนดตัวหนา/บาง
    ไม่ยุ่งกับฟอนต์/ขนาด เพราะสืบทอดจาก doc_setup() เดิม

    Parameters:
        doc: เอกสาร Word
        section_no: เลขหัวข้อ เช่น '2.1.1'
        title: ชื่อหัวข้อ
        left_cm: ระยะเยื้องซ้าย (cm)
        bold: ตัวหนา
        space_before_pt: ระยะห่างก่อนย่อหน้า (pt)
        space_after_pt: ระยะห่างหลังย่อหน้า (pt)
        use_thai_distribute: ถ้า True ใช้การจัดแนว thaiDistribute แทน left
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"[add_section_heading_tap] Start — section_no={section_no}, title={title}, left_cm={left_cm}, bold={bold}, distribute={use_thai_distribute}")

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0)             # บังคับให้บรรทัดที่ 2 (ที่ปัดตกมา) ชิดขอบซ้ายสุดเสมอ
    pf.first_line_indent = Cm(left_cm) # สั่งเยื้อง (Tab) เฉพาะบรรทัดแรกที่มีเลขหัวข้อ
    pf.space_before = Pt(space_before_pt)
    pf.space_after = Pt(space_after_pt)
    # บังคับให้บรรทัดในย่อหน้านี้ "ต้องอยู่หน้าเดียวกัน" ให้ได้มากที่สุด
    pf.keep_together = True 
    # ให้ย่อหน้านี้ติดกับหัวข้อหรือย่อหน้าถัดไป (ไม่ใช้เด็ดขาด)
    pf.keep_with_next = False
    pf.widow_control = True # ป้องกันบรรทัดเดียวหลุดไปหน้าอื่น

    # จัดแนวข้อความ: thaiDistribute สำหรับหัวข้อย่อยระดับ 2+
    if use_thai_distribute:
        set_thai_distributed(p)

    text = two_spaces_join(section_no, title)
    r = p.add_run(text)
    r.font.bold = bool(bold)
    
    apply_thai_run(r)
    logger.debug(f"[add_section_heading_tap] Finish — section_no={section_no}")
    return p

def format_deep_level_prefix(number: str, deep_format: str = "numbered") -> str:
    """
    สร้าง prefix สำหรับหัวข้อที่ลึกกว่าระดับสูงสุดที่แสดงเลขชุด (default: 4)

    Parameters:
        number: เลขหัวข้อเต็ม เช่น '2.1.1.1.1'
        deep_format: รูปแบบที่ต้องการ
            - "numbered": แสดงเป็น "1.", "2.", "3." หรือ "1.1", "1.2" (ตามระดับชั้นที่ 5-6)
            - "dash": แสดงเป็น "–" (em-dash)
            - "thai_alpha": แสดงเป็น "ก)", "ข)", "ค)" ...

    Returns:
        str: prefix ที่พร้อมใช้แสดงในเอกสาร
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"[format_deep_level_prefix] Start — number={number}, deep_format={deep_format}")

    parts = str(number).split(".")
    # ระดับ 5 คือ parts[4], ระดับ 6 คือ parts[5] (หากมี)
    deep_parts = parts[4:] if len(parts) > 4 else []

    if deep_format == "numbered":
        if len(deep_parts) == 1:
            result = f"{deep_parts[0]}."
        elif len(deep_parts) >= 2:
            result = f"{deep_parts[0]}.{deep_parts[1]}"
        else:
            result = f"{parts[-1]}." if parts else "1."
    elif deep_format == "thai_alpha":
        idx = int(parts[-1]) if parts and parts[-1].isdigit() else 1
        alpha_idx = (idx - 1) % len(THAI_ALPHA)
        result = f"{THAI_ALPHA[alpha_idx]})"
    else:  # "dash" or fallback
        result = "-"

    logger.debug(f"[format_deep_level_prefix] Finish — result={result}")
    return result


def make_heading_tap_func_map(
    *,
    level_tap_cm: dict[int, float] | None = None,
    level_bold: dict[int, bool] | None = None,
    alpha_level: int = 5,
    alpha_list: list[str] | None = None,
    fallback_left_cm: float = 0.0,
    deep_format: str = "numbered",
    max_numeric_depth: int = 4,
):
    """
    คืนฟังก์ชัน heading_func(doc, number, title, level=?)

    Parameters:
        level_tap_cm: ระยะเยื้องตามระดับ เช่น {1:0, 2:0.75, 3:1.75, 4:3.15, 5:4.80}
        level_bold: ตัวหนา/บาง ตามระดับ เช่น {1:True, 2:False, ...}
        alpha_level: (deprecated) ระดับที่ใช้อักษรไทย — ถูกแทนที่ด้วย deep_format
        alpha_list: ลิสต์อักษรไทย (fallback)
        fallback_left_cm: ระยะเยื้อง default หากไม่มีใน level_tap_cm
        deep_format: รูปแบบหัวข้อระดับลึกกว่า max_numeric_depth
            - "numbered": ลำดับเลข 1. 2. 3. (default)
            - "dash": ขีด –
            - "thai_alpha": อักษรไทย ก) ข) ค)
        max_numeric_depth: ระดับสูงสุดที่แสดงเลขชุด x.x.x.x (default: 4)

    Returns:
        callable: heading_func(doc, number, title, level=None)
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"[make_heading_tap_func_map] Start — deep_format={deep_format}, max_numeric_depth={max_numeric_depth}")

    level_tap_cm = level_tap_cm or {}
    level_bold = level_bold or {}
    alpha_list = alpha_list or THAI_ALPHA

    def heading_func(d, number, text, level: int | None = None):
        """
        วาดหัวข้อในเอกสาร Word โดยตัดสินรูปแบบตามระดับความลึก

        Parameters:
            d: เอกสาร Word document
            number: เลขหัวข้อ เช่น '2.1.1.1'
            text: ชื่อหัวข้อ
            level: ระดับความลึก (ถ้าไม่ระบุจะคำนวณจาก number)
        """
        lv = level_inside_chapter_py(number) if level is None else int(level) or level_inside_chapter_py(number)
        left_cm = level_tap_cm.get(lv, fallback_left_cm)
        is_bold = level_bold.get(lv, False)

        # กำหนดว่าควรใช้ thaiDistribute หรือไม่ (ระดับ >= 2)
        use_distribute = lv >= 2

        show_no = str(number)

        # ตรวจสอบว่าระดับลึกเกินกว่า max_numeric_depth หรือไม่ (ปกติคือ 4 ระดับแรก x.x.x.x)
        if lv >= max_numeric_depth:
            # เงื่อนไขพิเศษ: หากเลือกรูปแบบ 'thai_alpha' ระดับที่ 5 (lv=4) ให้ยังคงแสดงเป็นตัวเลข x.x.x.x.x ปกติ
            # จะเริ่มใช้ ก) ข) ค) ที่ระดับ 6 (lv=5) เป็นต้นไป
            if lv == 4 and deep_format == "thai_alpha":
                pass # ใช้ show_no = number (ตัวเลข)
            else:
                # ใช้รูปแบบตาม deep_format ที่ผู้ใช้เลือก (ระดับลึกกว่า x.x.x.x)
                show_no = format_deep_level_prefix(number, deep_format)

        return add_section_heading_tap(d, show_no, text, left_cm=left_cm, bold=is_bold, use_thai_distribute=use_distribute)

    logger.debug(f"[make_heading_tap_func_map] Finish — heading_func created")
    return heading_func

# ----------function for views helpers ----------
def _t(v: Any) -> str:
    return (v or "").strip() if isinstance(v, str) else ""

def _safe_parse_list(raw: Any, fallback: list = None) -> list:
    if isinstance(raw, list):
        return raw
    try:
        data = json.loads(raw or "[]")
        return data if isinstance(data, list) else (fallback or [])
    except Exception:
        return fallback or []

def _default_sections_for_ui() -> List[Dict[str, Any]]:
    # UI ต้องการหัวข้อแรกแบบ paragraphs, ที่เหลือใช้ body+points
    out: List[Dict[str, Any]] = []
    for i, t in enumerate(DEFAULT_TITLES):
        if i == 0:
            out.append({"title": t, "paragraphs": [], "points": []})
        else:
            out.append({"title": t, "body": "", "points": []})
    return out

# ---------- 1) iterator กลาง: คืน (title, body, mains) ----------
def iter_sections(sections_any: Any,*,first_section_mode: str = "paragraphs",  ) -> Iterable[Tuple[str, str, List[Dict[str, Any]]]]:
    """
    รับ schema ได้หลายแบบจาก UI/DB แล้ว 'normalize' ให้เป็น:
      - title: str
      - body: str
      - mains: List[{"text": str, "subs": List[str]}]
    โดย:
      - ถ้า first_section_mode == "paragraphs": หัวข้อแรกใช้ paragraphs (แต่จะคืน body="" และ mains=[])
      - หัวข้ออื่น ๆ แปลง points->mains ได้
    """
    sections = _safe_parse_list(sections_any, [])
    for i, sec in enumerate(sections):
        if not isinstance(sec, dict):
            continue

        title = _t(sec.get("title") or sec.get("header") or sec.get("name"))
        body  = _t(sec.get("body") or sec.get("content") or sec.get("desc"))

        # mains รับได้ทั้ง mains/points/items
        points = sec.get("mains")
        if not isinstance(points, list):
            points = sec.get("points")
        if not isinstance(points, list):
            points = sec.get("items")
        points = points if isinstance(points, list) else []

        mains: List[Dict[str, Any]] = []
        for p in points:
            if isinstance(p, dict):
                text = _t(p.get("text") or p.get("main") or p.get("title") or p.get("name"))
                subs_in = p.get("subs") if isinstance(p.get("subs"), list) else []
                subs = [_t(s if isinstance(s, str) else (s.get("text") if isinstance(s, dict) else "")) for s in subs_in]
                mains.append({"text": text, "subs": [s for s in subs if s]})
            elif isinstance(p, str):
                mains.append({"text": _t(p), "subs": []})

        # หัวข้อแรกแบบ paragraphs: ไม่คืน mains; body สำหรับหัวข้อแรกคงปล่อยว่างไป
        if i == 0 and first_section_mode == "paragraphs":
            yield (title, "", [])   # เนื้อหาย่อหน้าใหญ่ให้ไปอ่านจาก sec["paragraphs"] ฝั่งเอกสาร
        else:
            yield (title, body, mains)

# ---------- 2) UI -> DB (เซฟเป็น mains คงที่ ใช้ได้ทุกบท) ----------
def sections_db_from_ui(
    ui_any: Any,
    *,
    default_titles: Optional[List[str]] = None,
    first_section_mode: str = "paragraphs",  # "paragraphs" | "body"
) -> List[Dict[str, Any]]:
    ui = _safe_parse_list(ui_any, [])
    out: List[Dict[str, Any]] = []

    for i, sec in enumerate(ui):
        if not isinstance(sec, dict):
            continue
        title = _t(sec.get("title") or (default_titles[i] if default_titles and i < len(default_titles) else ""))

        if i == 0 and first_section_mode == "paragraphs":
            # บทที่ 1 (หรือบทไหนก็ตามที่อยากใช้ paragraphs)
            paras_in = sec.get("paragraphs")
            paras = []
            if isinstance(paras_in, list):
                for it in paras_in:
                    s = _t(it if isinstance(it, str) else (it.get("text") if isinstance(it, dict) else ""))
                    if s: paras.append(s)
            body = "\n\n".join(paras)  # เก็บ body ไว้เผื่อระบบเก่า
            out.append({"title": title, "paragraphs": paras, "body": body, "mains": []})
            continue

        # ที่เหลือ: normalize เป็น mains เสมอ (รองรับ points/mains)
        body = _t(sec.get("body"))
        mains_out: List[Dict[str, Any]] = []

        if isinstance(sec.get("mains"), list) and sec["mains"]:
            for m in sec["mains"]:
                if not isinstance(m, dict): continue
                text = _t(m.get("text") or m.get("title") or m.get("name"))
                subs_in = m.get("subs") if isinstance(m.get("subs"), list) else []
                subs = [_t(s if isinstance(s, str) else (s.get("text") if isinstance(s, dict) else "")) for s in subs_in]
                mains_out.append({"text": text, "subs": [x for x in subs if x]})
        elif isinstance(sec.get("points"), list):
            for p in sec["points"]:
                if isinstance(p, dict):
                    text = _t(p.get("main") or p.get("text") or p.get("title"))
                    subs_in = p.get("subs") if isinstance(p.get("subs"), list) else []
                    subs = [_t(s if isinstance(s, str) else (s.get("text") if isinstance(s, dict) else "")) for s in subs_in]
                    mains_out.append({"text": text, "subs": [x for x in subs if x]})
                elif isinstance(p, str):
                    txt = _t(p)
                    if txt: mains_out.append({"text": txt, "subs": []})

        out.append({"title": title, "body": body, "mains": mains_out})

    return out

# ---------- 3) DB -> UI (คืน schema เดิมสำหรับฟอร์ม: หัวข้อแรก paragraphs, ที่เหลือ body+points) ----------
def sections_ui_from_db(
    db_any: Any,
    *,
    default_titles: Optional[List[str]] = None,
    first_section_mode: str = "paragraphs",
) -> List[Dict[str, Any]]:
    db = _safe_parse_list(db_any, [])

    # เตรียมโครง UI ตามหัวข้อ
    ui: List[Dict[str, Any]] = []
    total = max(len(db), len(default_titles or []))
    for i in range(total or 1):
        t = (default_titles[i] if default_titles and i < len(default_titles) else "")
        if i == 0 and first_section_mode == "paragraphs":
            ui.append({"title": t, "paragraphs": [], "points": []})
        else:
            ui.append({"title": t, "body": "", "points": []})

    for i, sec in enumerate(db):
        if not isinstance(sec, dict) or i >= len(ui):
            continue
        title = _t(sec.get("title") or (default_titles[i] if default_titles and i < len(default_titles) else ""))

        if i == 0 and first_section_mode == "paragraphs":
            paras = []
            if isinstance(sec.get("paragraphs"), list) and sec["paragraphs"]:
                for it in sec["paragraphs"]:
                    s = _t(it if isinstance(it, str) else (it.get("text") if isinstance(it, dict) else ""))
                    if s: paras.append(s)
            else:
                body = _t(sec.get("body"))
                if body:
                    paras = [p.strip() for p in body.replace("\r\n", "\n").split("\n\n") if p.strip()]
            ui[i]["title"] = title
            ui[i]["paragraphs"] = paras
            continue

        ui[i]["title"] = title
        ui[i]["body"] = _t(sec.get("body"))
        points = []
        mains = sec.get("mains") if isinstance(sec.get("mains"), list) else []
        for m in mains:
            if not isinstance(m, dict): 
                if isinstance(m, str):
                    points.append({"main": _t(m), "subs": []})
                continue
            main_text = _t(m.get("text") or m.get("title") or m.get("name"))
            subs_out = []
            subs = m.get("subs") if isinstance(m.get("subs"), list) else []
            for s in subs:
                subs_out.append(_t(s if isinstance(s, str) else (s.get("text") if isinstance(s, dict) else "")))
            points.append({"main": main_text, "subs": [x for x in subs_out if x]})
        ui[i]["points"] = points

    return ui

# ---------- 4) สำหรับเอนจินเอกสาร: ค้ำประกันโครงสร้างก่อน render ----------
def sections_doc_safe(
    sections_any: Any,
    *,
    default_titles: List[str],
    first_section_mode: str = "paragraphs",
) -> List[Dict[str, Any]]:
    
    raw = _safe_parse_list(sections_any, [])
    want_n = len(default_titles or [])

    out: List[Dict[str, Any]] = []
    for i in range(want_n or 1):
        t = default_titles[i] if default_titles and i < len(default_titles) else ""
        if i == 0 and first_section_mode == "paragraphs":
            out.append({"title": t, "body": "", "paragraphs": [], "mains": []})
        else:
            out.append({"title": t, "body": "", "mains": []})

    for i in range(min(len(raw), len(out))):
        src = raw[i] if isinstance(raw[i], dict) else {}
        title = _t(src.get("title") or out[i]["title"])
        body  = _t(src.get("body"))

        if i == 0 and first_section_mode == "paragraphs":
            paras = []
            if isinstance(src.get("paragraphs"), list):
                for p in src["paragraphs"]:
                    s = _t(p if isinstance(p, str) else (p.get("text") if isinstance(p, dict) else ""))
                    if s: paras.append(s)
            if not paras and body:
                paras = [p.strip() for p in body.replace("\r\n","\n").split("\n\n") if p.strip()]
            out[i].update({"title": title, "body": body, "paragraphs": paras, "mains": []})
        else:
            mains_out = []
            mains_in = src.get("mains") if isinstance(src.get("mains"), list) else []
            for m in mains_in:
                if isinstance(m, dict):
                    text = _t(m.get("text") or m.get("title") or m.get("name"))
                    subs_in = m.get("subs") if isinstance(m.get("subs"), list) else []
                    subs = [_t(s if isinstance(s, str) else (s.get("text") if isinstance(s, dict) else "")) for s in subs_in]
                    mains_out.append({"text": text, "subs": [x for x in subs if x]})
                elif isinstance(m, str):
                    mains_out.append({"text": _t(m), "subs": []})
            out[i].update({"title": title, "body": body, "mains": mains_out})

    return out

