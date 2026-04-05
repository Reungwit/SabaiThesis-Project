# man_doc/doc_chapter1.py
from typing import List, Dict, Any

from docx import Document
from docx.shared import Pt, Inches, Cm
from man_doc.doc_function import *

CHAPTER_NO = 1
TITLE_PT = 20



def _convert_recursive(mains: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for m in mains:
        if not isinstance(m, dict): continue
        node = {"text": t(m.get("text")), "children": []}
        subs = as_list(m.get("subs"))
        for s in subs:
            if isinstance(s, str):
                node["children"].append({"text": t(s), "children": []})
            elif isinstance(s, dict):
                node["children"].append({
                    "text": t(s.get("text")),
                    "children": _convert_recursive(s.get("subs") or [])
                })
        out.append(node)
    return out

#  เพิ่ม start_page=None ใน parameter สำหรับสารบัญ
def doc_chapter1(intro_body: str, sections_json: List[Dict[str, Any]], media_root="", start_page=None, chapter_title="บทนำ", deep_format="numbered") -> Document:
    """
    สร้างเอกสาร Word สำหรับบทที่ 1

    Parameters:
        intro_body: เนื้อหาบทนำ (ข้อความธรรมดา)
        sections_json: โครงสร้างหัวข้อและเนื้อหา
        media_root: ที่อยู่โฟลเดอร์ Media
        start_page: เลขหน้าเริ่มต้น
        chapter_title: ชื่อบท
        deep_format: รูปแบบหัวข้อระดับลึก ("numbered"/"dash"/"thai_alpha")
    
    Returns:
        Document: เอกสาร Word ที่สร้างเสร็จ
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"[doc_chapter1] Start — deep_format={deep_format}")
    
    # ----------------- Setup -----------------
    doc = doc_setup()
    add_center_paragraph(doc, "บทที่ 1", bold=True, font_size=TITLE_PT)
    add_center_paragraph(doc, chapter_title, bold=True, font_size=TITLE_PT)
    
    apply_rest_page_margin(doc, top_inch=1.5)

    # ====================== บทนำ ======================
    doc.add_paragraph()
    intro_paras = [p.strip() for p in (intro_body or "").replace("\r\n", "\n").split("\n\n") if p.strip()]
    for para in intro_paras:
        add_wrapped_paragraph(doc, para, n=85, disth=True, custom_tap=0.75)

    doc.add_paragraph()

    # ====================== Heading Map ======================
    heading_func = make_heading_tap_func_map(
        level_tap_cm={
            1: 0.00,  # x.x
            2: 0.75,  # x.x.x
            3: 1.75,  # x.x.x.x
            4: 3.15,  # x.x.x.x.x (สูงสุดที่แสดงเลขชุด)
            5: 4.80,  # ระดับ 5+ ใช้ deep_format
        },
        level_bold={1: True, 2: False, 3: False, 4: False, 5: False},
        alpha_level=5,
        fallback_left_cm=0.0,
        deep_format=deep_format,
    )

    pic_counter = [0]
    seen_pics = set()
    sections = sections_json if isinstance(sections_json, list) else []

    # ====================== วาดหัวข้อทั้งหมด ======================
    for idx, sec in enumerate(sections):
        if not isinstance(sec, dict): continue

        sec_no = f"{CHAPTER_NO}.{idx + 1}"
        sec_title = t(sec.get("title"))
        # add_section_heading_level1_style_1(doc, sec_no, sec_title) ใช้ฟังก์ชันตัดคำจาก PythaiNLP
        add_section_heading_level1_style_1(doc, sec_no, sec_title)

        if idx == 0: # 1.1
            paras: List[str] = []
            if isinstance(sec.get("paragraphs"), list):
                for p in sec["paragraphs"]:
                    s = t(p if isinstance(p, str) else (p.get("text") if isinstance(p, dict) else ""))
                    if s: paras.append(s)
            else:
                body0 = t(sec.get("body"))
                if body0:
                    paras = [pp.strip() for pp in body0.replace("\r\n", "\n").split("\n\n") if pp.strip()]

            for p in paras:
                add_wrapped_paragraph(doc, p, n=85, disth=True, custom_tap=0.75)

        else: # 1.2+
            body = t(sec.get("body"))
            if body:
                add_intro_caption_paragraph(doc,body)

            items = as_list(sec.get("items"))
            if items:
                walk_item_tree(
                    doc, sec_no, items, chapter_no=CHAPTER_NO, media_root=media_root,
                    pic_counter=pic_counter, seen_pics=seen_pics,
                    heading_func=heading_func, body_func=add_body_paragraph_style_1,
                    caption_func=lambda *_args, **_kwargs: None,
                )

        doc.add_paragraph()
    
    add_page_number(doc, start_page=start_page, style='decimal')
    
    return doc