# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Any, Dict, List

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Pt
from docx.oxml.ns import qn
from man_doc.doc_function import *

# [แก้ไข] เพิ่มตัวแปรนี้เพื่อให้ views เรียกใช้ได้
DEFAULT_TITLES = [
    "บทนำ",
    "สรุปผลการดำเนินงาน",
    "อภิปรายผล",
    "ข้อเสนอแนะ",
]

CHAPTER_NO = 5

# 🟢 เพิ่มฟังก์ชันรองรับตาราง (ดึงจากบทที่ 3-4 เพื่อความเสถียรและมาตรฐานเดียวกัน)
def get_table_no(tinfo: Dict[str, Any], idx: int, chapter_no: int = CHAPTER_NO) -> str:
    raw = str(tinfo.get("table_no") or "").strip()
    if raw:
        return raw  
    return f"{chapter_no}-{idx}"

def add_tables_from_json(doc: Document, tables_json, font_name="TH SarabunPSK", base_pt=16):
    if not tables_json:
        return
    
    doc.add_paragraph("")
    for idx, tinfo in enumerate(tables_json, start=1):
        headers = tinfo.get("headers") or []
        rows    = tinfo.get("rows") or []
        caption = tinfo.get("caption") or ""

        table_no = get_table_no(tinfo, idx)

        if caption or table_no:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT

            r1 = p.add_run(f"ตารางที่ {table_no}  ")
            r1.bold = True
            r1.font.name = font_name
            r1._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
            r1.font.size = Pt(base_pt)

            r2 = p.add_run(caption)
            r2.font.name = font_name
            r2._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
            r2.font.size = Pt(base_pt)

        ncols = len(headers) or (len(rows[0]) if rows else 0)
        ncols = max(1, ncols)

        table = doc.add_table(rows=len(rows)+1, cols=ncols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = 'Table Grid'

        for ci in range(ncols):
            text = headers[ci] if ci < len(headers) else f"หัว {ci+1}"
            cell = table.cell(0, ci)
            cell.text = str(text)
            for run in cell.paragraphs[0].runs:
                run.font.bold = True
                run.font.name = font_name
                run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
                run.font.size = Pt(base_pt)

        for ri, row in enumerate(rows, start=1):
            for ci in range(ncols):
                v = row[ci] if ci < len(row) else ""
                cell = table.cell(ri, ci)
                cell.text = str(v)
                for run in cell.paragraphs[0].runs:
                    run.font.name = font_name
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
                    run.font.size = Pt(base_pt)

        for raw_note in as_list(tinfo.get("notes")):
            note = t(raw_note)
            if note:
                add_wrapped_paragraph(doc, f"จากตารางที่ {table_no}  {note}", n=95, custom_tap=0.75, disth=True)

        doc.add_paragraph("")

# 🟢 ใช้ custom_walk_item_tree ฉบับสมบูรณ์แทนของเดิม เพื่อดึงข้อความให้ครบถ้วน ไม่ตกหล่น
def custom_walk_item_tree(
    doc: Document,
    section_no: str,
    nodes: List[Any],
    *,
    chapter_no: int,
    media_root: str,
    pic_counter: List[int],
    seen_pics: set[str],
    heading_func,
    body_func,
    caption_func,
    level: int = 2
):
    for idx, node in enumerate(nodes):
        if not isinstance(node, dict):
            s = t(node)
            curr_no = f"{section_no}.{idx+1}" if section_no else f"{idx+1}"
            if s:
                try:
                    heading_func(doc, curr_no, s, level)
                except TypeError:
                    heading_func(doc, curr_no, s)
            continue

        override_no = t(node.get("title_no") or node.get("no"))
        curr_no = override_no if override_no else (f"{section_no}.{idx+1}" if section_no else f"{idx+1}")
        
        # ค้นหาชื่อหัวข้อครอบคลุมทุก Key ที่เป็นไปได้
        title_txt = t(node.get("text") or node.get("title") or node.get("name") or node.get("topic") or "")

        try:
            heading_func(doc, curr_no, title_txt, level)
        except TypeError:
            heading_func(doc, curr_no, title_txt)

        for p in as_list(node.get("paragraphs") or node.get("body_paragraphs")):
            s = t(p)
            if s: body_func(doc, s)

        for pinfo in as_list(node.get("pictures")):
            img_stream = get_image_stream(pinfo)
            if not img_stream: continue
            
            pic_key = pinfo.get("pic_path") or pinfo.get("path")
            if pic_key in seen_pics: continue
            seen_pics.add(pic_key)
            
            pic_counter[0] += 1
            run_no = pic_counter[0]
            add_picture_box_with_caption(
                doc, img_stream, pic_name=t((pinfo or {}).get("pic_name")),
                chapter_no=chapter_no, run_no=run_no
            )
            for cap in as_list(pinfo.get("captions")):
                caption_func(doc, cap)
            doc.add_paragraph("")

        node_tables = as_list(node.get("tables"))
        if node_tables:
            add_tables_from_json(doc, node_tables)

        children = as_list(node.get("items") or node.get("children"))
        if children:
            custom_walk_item_tree(
                doc,
                curr_no,
                children,
                chapter_no=chapter_no,
                media_root=media_root,
                pic_counter=pic_counter,
                seen_pics=seen_pics,
                heading_func=heading_func,
                body_func=body_func,
                caption_func=caption_func,
                level=level + 1
            )

def doc_chapter5(
    sections_any: Any,  
    *,
    media_root: str = "",
    start_page=None,
    chapter_title="สรุปผล อภิปรายผล และข้อเสนอแนะ\n",
    deep_format="numbered"
) -> Document:
    """
    สร้างเอกสาร Word สำหรับบทที่ 5

    Parameters:
        sections_any: โครงสร้างเนื้อหาทั้งหมด
        media_root: ที่อยู่โฟลเดอร์ Media
        start_page: เลขหน้าเริ่มต้น
        chapter_title: ชื่อบท
        deep_format: รูปแบบหัวข้อระดับลึก ("numbered"/"dash"/"thai_alpha")

    Returns:
        Document: เอกสาร Word
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"[doc_chapter5] Start — deep_format={deep_format}")
    
    # ---------- เตรียมเอกสาร ----------
    doc = doc_setup()

    # หัวกระดาษบท
    add_center_paragraph(doc, "บทที่ 5", bold=True, font_size=20)
    add_center_paragraph(doc, chapter_title, bold=True, font_size=20)
    
    apply_rest_page_margin(doc, top_inch=1.5)

    heading_func = make_heading_tap_func_map(
        level_tap_cm={
            1: 0.00,
            2: 0.75,
            3: 1.75,
            4: 3.15,
            5: 4.80,
        },
        level_bold={1: True, 2: False, 3: False, 4: False, 5: False},
        alpha_level=5,
        fallback_left_cm=0.0,
        deep_format=deep_format,
    )

    pic_counter = [0]
    seen_pics = set()

    all_sections = sections_any if isinstance(sections_any, list) else []

    # ---------------- ส่วนที่ 0: บทนำ ----------------
    if len(all_sections) > 0:
        intro_sec = all_sections[0]
        for p in as_list(intro_sec.get("paragraphs") or intro_sec.get("body_paragraphs")):
            s = t(p)
            if s:
                add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)
        
        intro_items = as_list(intro_sec.get("subnodes") or intro_sec.get("items") or intro_sec.get("children"))
        if intro_items:
            custom_walk_item_tree(
                doc,
                section_no="", 
                nodes=intro_items,
                chapter_no=CHAPTER_NO,
                media_root=media_root,
                pic_counter=pic_counter,
                seen_pics=seen_pics,
                heading_func=heading_func,
                body_func=add_body_paragraph_style_1,
                caption_func=lambda d, s: add_intro_caption_paragraph(
                    d, f"จากภาพที่ {CHAPTER_NO}-{pic_counter[0]}  {t(s)}",
                ),
                level=2
            )

    # ---------------- ส่วนที่ 1: เนื้อหาหลัก (5.1, 5.2, ...) ----------------
    for idx in range(1, len(all_sections)):
        sec = all_sections[idx]
        
        title_no = sec.get("title_no") or f"{CHAPTER_NO}.{idx}"
        title_txt = t(sec.get("title") or sec.get("text"))
        
        add_section_heading_level1_style_1(doc, title_no, title_txt)

        for p in as_list(sec.get("body_paragraphs") or sec.get("paragraphs")):
            s = t(p)
            if s:
                add_intro_caption_paragraph(doc,s)

        raw_items = sec.get("items") or sec.get("mains") or sec.get("children") or []
        
        if raw_items:
            custom_walk_item_tree(
                doc,
                section_no=title_no,  
                nodes=raw_items,
                chapter_no=CHAPTER_NO,
                media_root=media_root,
                pic_counter=pic_counter,
                seen_pics=seen_pics,
                heading_func=heading_func,        
                body_func=add_body_paragraph_style_1,
                caption_func=lambda d, s: add_intro_caption_paragraph(
                    d, f"จากภาพที่ {CHAPTER_NO}-{pic_counter[0]}  {t(s)}",
                ),
                level=2
            )

    add_page_number(doc, start_page=start_page, style='decimal')
    
    return doc

doc_chapter_5 = doc_chapter5
generate_doc = doc_chapter5