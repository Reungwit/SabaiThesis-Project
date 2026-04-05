# # -*- coding: utf-8 -*-
# from __future__ import annotations
# import os
# import json
# import requests  # [เพิ่มใหม่] สำหรับโหลดรูปจาก Cloud
# from io import BytesIO # [เพิ่มใหม่] สำหรับเก็บข้อมูลรูปภาพในหน่วยความจำ
# from typing import Any, Dict, List
# from docx import Document
# from django.conf import settings
# from django.core.files.storage import default_storage

# from man_doc.doc_function import *

# CHAPTER_NO = 2

# # ---------- [เพิ่มใหม่] ฟังก์ชันจัดการรูปภาพแบบ Fallback ----------

# def _get_img_stream(pinfo: Dict[str, Any]) -> Any | None:
#     """
#     ตรวจสอบและดึงข้อมูลรูปภาพ:
#     1. เช็คใน Local Media Root ก่อน (Path ตรงบน Disk)
#     2. ถ้าไม่เจอ ให้ลองดึงจาก pic_url (Cloud URL)
#     3. ถ้ายังไม่ได้ ให้ลองใช้ default_storage (GCS)
#     """
#     pic_path = pinfo.get('pic_path') or pinfo.get('path')
#     pic_url = pinfo.get('pic_url')

#     # 1. พยายามดึงจาก Local Disk ก่อน (เร็วที่สุด)
#     if pic_path:
#         local_full_path = os.path.join(settings.MEDIA_ROOT, pic_path)
#         if os.path.exists(local_full_path):
#             return local_full_path  # python-docx สามารถรับ string path ได้เลย

#     # 2. ถ้าไม่เจอในเครื่อง ให้ลองดึงผ่าน URL (Cloud)
#     if not pic_url and pic_path:
#         try:
#             pic_url = default_storage.url(pic_path)
#         except:
#             pass

#     if pic_url and pic_url.startswith('http'):
#         try:
#             resp = requests.get(pic_url, timeout=10)
#             if resp.status_code == 200:
#                 return BytesIO(resp.content)
#         except Exception as e:
#             print(f"Error downloading image from cloud: {e}")

#     return None

# # -----------------------------------------------------------

# def parse_intro_for_ch2(intro_body: Any) -> Dict[str, Any]:
#     out = {"paragraphs": [], "subnodes": []}
#     if not intro_body:
#         return out

#     if isinstance(intro_body, (dict, list, str)):
#         try:
#             data = json.loads(intro_body) if isinstance(intro_body, str) else intro_body
#             if isinstance(data, dict):
#                 paras = data.get("paragraphs") or []
#                 out["paragraphs"] = [t(x) for x in paras if t(x)]
                
#                 subs = data.get("subnodes") or []
#                 out["subnodes"] = [
#                     {"title": t(sn.get("title")), "paragraphs": as_list(sn.get("paragraphs"))} 
#                     for sn in subs if isinstance(sn, dict)
#                 ]
#                 return out 
#         except Exception:
#             pass 

#     s = t(intro_body)
#     if s:
#         out["paragraphs"] = [p.strip() for p in s.replace("\r\n", "\n").split("\n\n") if p.strip()] or [s]
    
#     return out  


# def doc_chapter2(
#     intro_body: Any = "",
#     sections_json: List[Dict[str, Any]] | None = None,
#     pictures: List[Dict[str, Any]] | None = None,
#     media_root: str = "",
#     start_page=None
# ) -> Document:
#     sections_json = sections_json or []
#     pictures = pictures or []

#     doc = doc_setup()

#     # ชื่อบท
#     add_center_paragraph(doc, "บทที่ 2", bold=True, font_size=20)
#     add_center_paragraph(doc, "เอกสารและงานวิจัยที่เกี่ยวข้อง\n", bold=True, font_size=20)

#     apply_rest_page_margin(doc, top_inch=1.5)

#     heading_func = make_heading_tap_func_map(
#         level_tap_cm={1: 0.00, 2: 0.75, 3: 1.75, 4: 3.15, 5: 4.80},
#         level_bold={1: True, 2: False, 3: False, 4: False, 5: False},
#         alpha_level=5,
#         fallback_left_cm=0.0,
#     )

#     # -------- บทนำ --------
#     intro = parse_intro_for_ch2(intro_body)
#     for s in intro.get("paragraphs", []):
#         if t(s):
#             add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)

#     for i, sn in enumerate(intro.get("subnodes") or []):
#         title_no = f"{CHAPTER_NO}.{i + 1}"
#         title_txt = t((sn or {}).get("title"))
#         if title_no or title_txt:
#             add_section_heading_level1_style_1(doc, title_no, title_txt)
#         for s in as_list((sn or {}).get("paragraphs")):
#             s = t(s)
#             if s: add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)

#     # -------- หัวข้อหลัก + ต้นไม้หัวข้อย่อย --------
#     pic_counter = [0]
#     seen_pics: set[str] = set()

#     for sec in sections_json:
#         sec_no = t((sec or {}).get("title_no"))
#         sec_title = t((sec or {}).get("title"))
#         if sec_no or sec_title:
#             add_section_heading_level1_style_1(doc, sec_no, sec_title)

#         for raw in as_list((sec or {}).get("body_paragraphs")):
#             s = t(raw)
#             if s:
#                 add_intro_caption_paragraph(doc, s)

#         # [แก้ไข] รูปของหัวข้อใหญ่ - ใช้ลอจิก Local-First
#         for pinfo in as_list((sec or {}).get("pictures")):
#             # เรียกใช้ฟังก์ชัน fallback ที่เราสร้างขึ้น
#             img_source = _get_img_stream(pinfo)
#             if not img_source:
#                 continue
            
#             pic_key = pinfo.get("pic_path") or pinfo.get("path")
#             if pic_key in seen_pics:
#                 continue
#             seen_pics.add(pic_key)
            
#             pic_counter[0] += 1
#             run_no = pic_counter[0]

#             add_picture_box_with_caption(
#                 doc, 
#                 img_source, # เป็นได้ทั้ง Path (String) หรือ BytesIO
#                 pic_name=t(pinfo.get("pic_name")),
#                 chapter_no=CHAPTER_NO, 
#                 run_no=run_no,
#             )
            
#             for cap in as_list(pinfo.get("captions")):
#                 s = t(cap)
#                 if s:
#                     add_paragraph_pix_table(doc, f"จากภาพที่ {CHAPTER_NO}-{run_no}  {s}")

#         walk_item_tree(
#             doc, 
#             sec_no, 
#             as_list((sec or {}).get("items")),
#             media_root=media_root, 
#             pic_counter=pic_counter, 
#             seen_pics=seen_pics,
#             chapter_no=CHAPTER_NO,
#             heading_func=heading_func,
#             body_func=add_body_paragraph_style_1,
#             caption_func=lambda d, s: add_paragraph_pix_table(
#                 d, f"จากภาพที่ {CHAPTER_NO}-{pic_counter[0]}  {t(s)}"
#             ),
            
#         )

#     add_page_number(doc, start_page=start_page, style='decimal')
    
#     return doc

# # aliases
# doc_chapter_2 = doc_chapter2
# generate_doc = doc_chapter2

# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import json
import requests  
from io import BytesIO 
from typing import Any, Dict, List
from docx import Document
from django.conf import settings
from django.core.files.storage import default_storage

# เพิ่ม Import สำหรับวาดตาราง
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Pt
from docx.oxml.ns import qn

from man_doc.doc_function import *

CHAPTER_NO = 2

# ---------- ฟังก์ชันจัดการรูปภาพแบบ Fallback ----------

def _get_img_stream(pinfo: Dict[str, Any]) -> Any | None:
    """
    ตรวจสอบและดึงข้อมูลรูปภาพ:
    1. เช็คใน Local Media Root ก่อน (Path ตรงบน Disk)
    2. ถ้าไม่เจอ ให้ลองดึงจาก pic_url (Cloud URL)
    3. ถ้ายังไม่ได้ ให้ลองใช้ default_storage (GCS)
    """
    pic_path = pinfo.get('pic_path') or pinfo.get('path')
    pic_url = pinfo.get('pic_url')

    # 1. พยายามดึงจาก Local Disk ก่อน (เร็วที่สุด)
    if pic_path:
        local_full_path = os.path.join(settings.MEDIA_ROOT, pic_path)
        if os.path.exists(local_full_path):
            return local_full_path  

    # 2. ถ้าไม่เจอในเครื่อง ให้ลองดึงผ่าน URL (Cloud)
    if not pic_url and pic_path:
        try:
            pic_url = default_storage.url(pic_path)
        except:
            pass

    if pic_url and pic_url.startswith('http'):
        try:
            resp = requests.get(pic_url, timeout=10)
            if resp.status_code == 200:
                return BytesIO(resp.content)
        except Exception as e:
            print(f"Error downloading image from cloud: {e}")

    return None

# ---------- 🟢 ฟังก์ชันวาดตาราง (นำมาตรฐานจากบท 3-5 มาใช้) ----------

def get_table_no(tinfo: Dict[str, Any], idx: int, chapter_no: int = CHAPTER_NO) -> str:
    raw = str(tinfo.get("table_no") or "").strip()
    if raw:
        return raw  
    return f"{chapter_no}-{idx}"

def add_tables_from_json(doc: Document, tables_json, font_name="TH SarabunPSK", base_pt=16):
    if not tables_json:
        return
    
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

# ---------- 🟢 ฟังก์ชันวาดหัวข้อย่อยฉบับสมบูรณ์ (ดึงข้อความครบ ไม่ลบรูปซ้ำ) ----------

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
        
        # ค้นหาชื่อหัวข้อครอบคลุมทุก Key ป้องกันข้อความหาย
        title_txt = t(node.get("text") or node.get("title") or node.get("name") or node.get("topic") or "")

        try:
            heading_func(doc, curr_no, title_txt, level)
        except TypeError:
            heading_func(doc, curr_no, title_txt)

        for p in as_list(node.get("paragraphs") or node.get("body_paragraphs")):
            s = t(p)
            if s: body_func(doc, s)

        # วาดรูปภาพ (ใช้ _get_img_stream ของบท 2 และปิดตัวเช็ครูปซ้ำ)
        for pinfo in as_list(node.get("pictures")):
            img_stream = _get_img_stream(pinfo)
            if not img_stream: continue
            
            pic_counter[0] += 1
            run_no = pic_counter[0]
            add_picture_box_with_caption(
                doc, img_stream, pic_name=t((pinfo or {}).get("pic_name")),
                chapter_no=chapter_no, run_no=run_no
            )
            for cap in as_list(pinfo.get("captions")):
                caption_func(doc, cap)
            doc.add_paragraph("")

        # แทรกตารางไว้ใต้หัวข้อย่อย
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

# -----------------------------------------------------------

def parse_intro_for_ch2(intro_body: Any) -> Dict[str, Any]:
    out = {"paragraphs": [], "subnodes": []}
    if not intro_body:
        return out

    if isinstance(intro_body, (dict, list, str)):
        try:
            data = json.loads(intro_body) if isinstance(intro_body, str) else intro_body
            if isinstance(data, dict):
                paras = data.get("paragraphs") or []
                out["paragraphs"] = [t(x) for x in paras if t(x)]
                
                subs = data.get("subnodes") or []
                out["subnodes"] = [
                    {"title": t(sn.get("title")), "paragraphs": as_list(sn.get("paragraphs"))} 
                    for sn in subs if isinstance(sn, dict)
                ]
                return out 
        except Exception:
            pass 

    s = t(intro_body)
    if s:
        out["paragraphs"] = [p.strip() for p in s.replace("\r\n", "\n").split("\n\n") if p.strip()] or [s]
    
    return out  


def doc_chapter2(
    intro_body: Any = "",
    sections_json: List[Dict[str, Any]] | None = None,
    pictures: List[Dict[str, Any]] | None = None,
    media_root: str = "",
    start_page=None,
    chapter_title="เอกสารและงานวิจัยที่เกี่ยวข้อง\n",
    deep_format="numbered"
) -> Document:
    """
    สร้างเอกสาร Word สำหรับบทที่ 2

    Parameters:
        intro_body: เนื้อหาบทนำ
        sections_json: โครงสร้างหัวข้อ
        pictures: รูปภาพ
        media_root: ที่อยู่โฟลเดอร์ Media
        start_page: เลขหน้าเริ่มต้น
        chapter_title: ชื่อบท
        deep_format: รูปแบบหัวข้อระดับลึก ("numbered"/"dash"/"thai_alpha")

    Returns:
        Document: เอกสาร Word
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"[doc_chapter2] Start — deep_format={deep_format}")

    sections_json = sections_json or []
    pictures = pictures or []

    doc = doc_setup()

    # ชื่อบท
    add_center_paragraph(doc, "บทที่ 2", bold=True, font_size=20)
    add_center_paragraph(doc, chapter_title, bold=True, font_size=20)

    apply_rest_page_margin(doc, top_inch=1.5)

    heading_func = make_heading_tap_func_map(
        level_tap_cm={1: 0.00, 2: 0.75, 3: 1.75, 4: 3.15, 5: 4.80},
        level_bold={1: True, 2: False, 3: False, 4: False, 5: False},
        alpha_level=5,
        fallback_left_cm=0.0,
        deep_format=deep_format,
    )

    # -------- บทนำ --------
    intro = parse_intro_for_ch2(intro_body)
    for s in intro.get("paragraphs", []):
        if t(s):
            add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)

    for i, sn in enumerate(intro.get("subnodes") or []):
        title_no = f"{CHAPTER_NO}.{i + 1}"
        title_txt = t((sn or {}).get("title"))
        if title_no or title_txt:
            add_section_heading_level1_style_1(doc, title_no, title_txt)
        for s in as_list((sn or {}).get("paragraphs")):
            s = t(s)
            if s: add_wrapped_paragraph(doc, s, n=85, custom_tap=0.75, disth=True)

    # -------- หัวข้อหลัก + ต้นไม้หัวข้อย่อย --------
    pic_counter = [0]
    seen_pics: set[str] = set()

    for sec in sections_json:
        sec_no = t((sec or {}).get("title_no"))
        sec_title = t((sec or {}).get("title"))
        if sec_no or sec_title:
            add_section_heading_level1_style_1(doc, sec_no, sec_title)

        for raw in as_list((sec or {}).get("body_paragraphs")):
            s = t(raw)
            if s:
                add_intro_caption_paragraph(doc, s)

        # วาดรูปของหัวข้อใหญ่ (ลบการเช็ครูปซ้ำออกแล้ว)
        for pinfo in as_list((sec or {}).get("pictures")):
            img_source = _get_img_stream(pinfo)
            if not img_source:
                continue
            
            pic_counter[0] += 1
            run_no = pic_counter[0]

            add_picture_box_with_caption(
                doc, 
                img_source, 
                pic_name=t(pinfo.get("pic_name")),
                chapter_no=CHAPTER_NO, 
                run_no=run_no,
            )
            
            for cap in as_list(pinfo.get("captions")):
                s = t(cap)
                if s:
                    add_paragraph_pix_table(doc, f"จากภาพที่ {CHAPTER_NO}-{run_no}  {s}")

        # วาดตารางของหัวข้อใหญ่
        sec_tables = as_list((sec or {}).get("tables"))
        if sec_tables:
            add_tables_from_json(doc, sec_tables)

        # 🟢 เปลี่ยนมาใช้ custom_walk_item_tree
        custom_walk_item_tree(
            doc, 
            sec_no, 
            as_list((sec or {}).get("items")),
            media_root=media_root, 
            pic_counter=pic_counter, 
            seen_pics=seen_pics,
            chapter_no=CHAPTER_NO,
            heading_func=heading_func,
            body_func=add_body_paragraph_style_1,
            caption_func=lambda d, s: add_paragraph_pix_table(
                d, f"จากภาพที่ {CHAPTER_NO}-{pic_counter[0]}  {t(s)}"
            ),
            level=2
        )

    add_page_number(doc, start_page=start_page, style='decimal')
    
    return doc

# aliases
doc_chapter_2 = doc_chapter2
generate_doc = doc_chapter2