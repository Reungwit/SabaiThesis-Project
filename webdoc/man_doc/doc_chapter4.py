# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Any, Dict, List

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Pt
from docx.oxml.ns import qn

from man_doc.doc_function import *

CHAPTER_NO = 4   

def get_table_no(tinfo: Dict[str, Any], idx: int, chapter_no: int = CHAPTER_NO) -> str:
    raw = str(tinfo.get("table_no") or "").strip()
    if raw:
        return raw  
    return f"{chapter_no}-{idx}"

def add_tables_from_json(doc: Document, tables_json, font_name="TH SarabunPSK", base_pt=16):
    if not tables_json:
        return
    
    # doc.add_paragraph("")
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
                add_wrapped_paragraph(doc, f"จากตารางที่ {table_no}  {note}", n=85, custom_tap=0.75, disth=True)

        doc.add_paragraph("")

# 🟢 ฟังก์ชันฉบับสมบูรณ์ (ตัวเดียวกับบทที่ 3): รันเลขข้ออัตโนมัติ และดึงตารางให้แสดงตามหัวข้อย่อย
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
            # 1. กรณีหัวข้อมาเป็นข้อความธรรมดา
            s = t(node)
            curr_no = f"{section_no}.{idx+1}" if section_no else f"{idx+1}"
            if s:
                try:
                    heading_func(doc, curr_no, s, level)
                except TypeError:
                    heading_func(doc, curr_no, s)
            continue

        # 2. กรณีข้อมูลมาเป็น Dict สร้างเลขหัวข้อตามลำดับชั้น
        override_no = t(node.get("title_no") or node.get("no"))
        curr_no = override_no if override_no else (f"{section_no}.{idx+1}" if section_no else f"{idx+1}")
        
        # 3. ดึงชื่อหัวข้อโดยค้นหาจากทุก Key ที่เป็นไปได้
        title_txt = t(node.get("text") or node.get("title") or node.get("name") or node.get("topic") or "")

        # 4. วาดชื่อหัวข้อ
        try:
            heading_func(doc, curr_no, title_txt, level)
        except TypeError:
            heading_func(doc, curr_no, title_txt)

        # 5. วาดเนื้อหา Paragraph
        for p in as_list(node.get("paragraphs") or node.get("body_paragraphs")):
            s = t(p)
            if s: body_func(doc, s)

        # 6. วาดรูปภาพ
        for pinfo in as_list(node.get("pictures")):
            img_stream = get_image_stream(pinfo)
            if not img_stream: continue
            
            pic_key = pinfo.get("pic_path") or pinfo.get("path")
            if pic_key in seen_pics:
                continue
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

        # 🟢 7. แทรกตารางไว้ใต้หัวข้อย่อย
        node_tables = as_list(node.get("tables"))
        if node_tables:
            add_tables_from_json(doc, node_tables)

        # 8. วนลูปทำซ้ำสำหรับหัวข้อย่อยที่ซ้อนลึกลงไปอีก (Recursive)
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


def _render_intro(
    doc: Document,
    intro_any: Any,
    *,
    media_root: str,
    chapter_no: int,
    pic_counter: List[int],
    seen_pics: set[str],
    heading_func,
) -> None:
    if isinstance(intro_any, dict):
        for raw in as_list(intro_any.get("paragraphs")):
            s = t(raw)
            if s:
                add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)

        for idx, sn in enumerate(as_list(intro_any.get("subnodes"))):
            title_txt = t((sn or {}).get("title"))
            title_no = f"{chapter_no}.{idx+1}"

            if title_no or title_txt:
                add_section_heading_level2_plus_style_1(doc, title_no, title_txt)

            for p in as_list((sn or {}).get("paragraphs")):
                s = t(p)
                if s:
                    add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)

        for pinfo in as_list(intro_any.get("pictures")):
            # 🔹 ดึงรูปเป็น Stream จาก Cloud
            img_stream = get_image_stream(pinfo)
            if not img_stream:
                continue
            
            pic_key = pinfo.get("pic_path") or pinfo.get("path")
            if pic_key in seen_pics:
                continue
            seen_pics.add(pic_key)
            
            pic_counter[0] += 1
            run_no = pic_counter[0]

            add_picture_box_with_caption(
                doc,
                img_stream,
                pic_name=t((pinfo or {}).get("pic_name")),
                chapter_no=chapter_no,
                run_no=run_no,
            )
            for cap in as_list(pinfo.get("captions")):
                s = t(cap)
                if s:
                    add_intro_caption_paragraph(doc, f"จากภาพที่ {chapter_no}-{run_no}  {s}")
            doc.add_paragraph("")

        items = as_list(intro_any.get("items"))
        if items:
            # 🟢 เปลี่ยนมาใช้ custom_walk_item_tree
            custom_walk_item_tree(
                doc,
                section_no="",
                nodes=items,
                chapter_no=chapter_no,
                media_root=media_root,
                pic_counter=pic_counter,
                seen_pics=seen_pics,
                heading_func=heading_func,
                body_func=add_body_paragraph_style_1,
                caption_func=lambda d, s: add_intro_caption_paragraph(
                    d, f"จากภาพที่ {chapter_no}-{pic_counter[0]}  {t(s)}",
                ),
                level=2
            )
            doc.add_paragraph("")
        
        return

    s = t(intro_any)
    if s:
        add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)

def _render_sections(
    doc: Document,
    sections_json: List[Dict[str, Any]] | None,
    *,
    media_root: str,
    chapter_no: int,
    heading_func,
    pic_counter: List[int],
    seen_pics: set[str],
) -> None:
    sections_json = sections_json or []

    for sec in sections_json:
        sec_no    = t((sec or {}).get("title_no"))
        sec_title = t((sec or {}).get("title"))

        if sec_no or sec_title:
            add_section_heading_level1_style_1(doc, sec_no, sec_title)

        for raw in as_list((sec or {}).get("body_paragraphs")):
            s = t(raw)
            if s:
                add_intro_caption_paragraph(doc,s)

        for pinfo in as_list((sec or {}).get("pictures")):
            # 🔹 ดึงรูปเป็น Stream จาก Cloud
            img_stream = get_image_stream(pinfo)
            if not img_stream:
                continue
            
            pic_key = pinfo.get("pic_path") or pinfo.get("path")
            if pic_key in seen_pics:
                continue
            seen_pics.add(pic_key)
            
            pic_counter[0] += 1
            run_no = pic_counter[0]

            add_picture_box_with_caption(
                doc,
                img_stream,
                pic_name=t((pinfo or {}).get("pic_name")),
                chapter_no=chapter_no,
                run_no=run_no,
            )
            for cap in as_list(pinfo.get("captions")):
                s = t(cap)
                if s:
                    add_intro_caption_paragraph(doc, f"จากภาพที่ {chapter_no}-{run_no}  {s}")
            doc.add_paragraph("")

        # 🟢 เพิ่มส่วนนี้: ดึงข้อมูลตารางที่อยู่ในแต่ละ Section ออกมาวาดให้แทรกตามหัวข้อ
        sec_tables = as_list((sec or {}).get("tables"))
        if sec_tables:
            add_tables_from_json(doc, sec_tables)

        # 🟢 เปลี่ยนมาใช้ custom_walk_item_tree
        custom_walk_item_tree(
            doc,
            sec_no,
            as_list((sec or {}).get("items")),
            chapter_no=chapter_no,
            media_root=media_root,
            pic_counter=pic_counter,
            seen_pics=seen_pics,
            heading_func=heading_func,
            body_func=add_body_paragraph_style_1,
            caption_func=lambda d, s: add_intro_caption_paragraph(
                d, f"จากภาพที่ {chapter_no}-{pic_counter[0]}  {t(s)}",
            ),
            level=2
        )

def doc_chapter4(
    intro_body: Any = "",
    sections_json: List[Dict[str, Any]] | None = None,
    tables_json: List[Dict[str, Any]] | None = None,
    media_root: str = "",
    start_page=None
) -> Document:
    doc = doc_setup()

    add_center_paragraph(doc, "บทที่ 4", bold=True, font_size=20)
    add_center_paragraph(doc, "ผลการวิจัย\n", bold=True, font_size=20)

    apply_rest_page_margin(doc, top_inch=1.5)

    heading_func = make_heading_tap_func_map(
        level_tap_cm={
            1: 0.00,  # 2.x
            2: 0.75,  # 2.x.x
            3: 1.75,  # 2.x.x.x
            4: 3.15,  # 2.x.x.x.x
            5: 4.80,  # level 5 (ก) ข) ... ) ปรับได้
        },
        level_bold={1: True, 2: False, 3: False, 4: False, 5: False},
        alpha_level=5,       
        fallback_left_cm=0.0,
    )

    pic_counter = [0]
    seen_pics: set[str] = set()

    _render_intro(
        doc,
        intro_body,
        media_root=media_root,
        chapter_no=CHAPTER_NO,
        pic_counter=pic_counter,
        seen_pics=seen_pics,
        heading_func=heading_func,
    )

    _render_sections(
        doc,
        sections_json or [],
        media_root=media_root,
        chapter_no=CHAPTER_NO,
        heading_func=heading_func,
        pic_counter=pic_counter,
        seen_pics=seen_pics,
    )

    # 🛑 ปิดการวาดตารางท้ายเอกสาร
    # add_tables_from_json(doc, tables_json)
    add_page_number(doc, start_page=start_page, style='decimal')
    
    return doc

doc_chapter_4 = doc_chapter4
generate_doc = doc_chapter4