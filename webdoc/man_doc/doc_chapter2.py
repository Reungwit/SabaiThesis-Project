# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import json
import requests  # [เพิ่มใหม่] สำหรับโหลดรูปจาก Cloud
from io import BytesIO # [เพิ่มใหม่] สำหรับเก็บข้อมูลรูปภาพในหน่วยความจำ
from typing import Any, Dict, List
from docx import Document
from django.conf import settings
from django.core.files.storage import default_storage

from man_doc.doc_function import *

CHAPTER_NO = 2

# ---------- [เพิ่มใหม่] ฟังก์ชันจัดการรูปภาพแบบ Fallback ----------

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
            return local_full_path  # python-docx สามารถรับ string path ได้เลย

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
    start_page=None
) -> Document:
    sections_json = sections_json or []
    pictures = pictures or []

    doc = doc_setup()

    # ชื่อบท
    add_center_paragraph(doc, "บทที่ 2", bold=True, font_size=20)
    add_center_paragraph(doc, "เอกสารและงานวิจัยที่เกี่ยวข้อง\n", bold=True, font_size=20)

    apply_rest_page_margin(doc, top_inch=1.5)

    heading_func = make_heading_tap_func_map(
        level_tap_cm={1: 0.00, 2: 0.75, 3: 1.75, 4: 3.15, 5: 4.80},
        level_bold={1: True, 2: False, 3: False, 4: False, 5: False},
        alpha_level=5,
        fallback_left_cm=0.0,
    )

    # -------- บทนำ --------
    intro = parse_intro_for_ch2(intro_body)
    for s in intro.get("paragraphs", []):
        if t(s):
            add_wrapped_paragraph(doc, s, n=120, custom_tap=0.75, disth=True)

    for i, sn in enumerate(intro.get("subnodes") or []):
        title_no = f"{CHAPTER_NO}.{i + 1}"
        title_txt = t((sn or {}).get("title"))
        if title_no or title_txt:
            add_section_heading_level1_style_1(doc, title_no, title_txt)
        for s in as_list((sn or {}).get("paragraphs")):
            s = t(s)
            if s: add_wrapped_paragraph(doc, s, n=95, custom_tap=0.75, disth=True)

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

        # [แก้ไข] รูปของหัวข้อใหญ่ - ใช้ลอจิก Local-First
        for pinfo in as_list((sec or {}).get("pictures")):
            # เรียกใช้ฟังก์ชัน fallback ที่เราสร้างขึ้น
            img_source = _get_img_stream(pinfo)
            if not img_source:
                continue
            
            pic_key = pinfo.get("pic_path") or pinfo.get("path")
            if pic_key in seen_pics:
                continue
            seen_pics.add(pic_key)
            
            pic_counter[0] += 1
            run_no = pic_counter[0]

            add_picture_box_with_caption(
                doc, 
                img_source, # เป็นได้ทั้ง Path (String) หรือ BytesIO
                pic_name=t(pinfo.get("pic_name")),
                chapter_no=CHAPTER_NO, 
                run_no=run_no,
            )
            
            for cap in as_list(pinfo.get("captions")):
                s = t(cap)
                if s:
                    add_paragraph_pix_table(doc, f"จากภาพที่ {CHAPTER_NO}-{run_no}  {s}")

        walk_item_tree(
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
            
        )

    add_page_number(doc, start_page=start_page, style='decimal')
    
    return doc

# aliases
doc_chapter_2 = doc_chapter2
generate_doc = doc_chapter2