# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Any, Dict, List

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from webdoc.man_doc.doc_function import *

# [แก้ไข] เพิ่มตัวแปรนี้เพื่อให้ views เรียกใช้ได้
DEFAULT_TITLES = [
    "บทนำ",
    "สรุปผลการดำเนินงาน",
    "อภิปรายผล",
    "ข้อเสนอแนะ",
]

CHAPTER_NO = 5

# ฟังก์ชันแปลงข้อมูลจาก text/children (JS บท 5) -> title/items (Standard บท 2-4)
def normalize_ch5_node(node: Dict[str, Any]) -> Dict[str, Any]:
    new_node = {}
    
    # 1. แปลง text เป็น title
    # (บางที DB เก็บเป็น text, บางทีเป็น title ดักไว้ทั้งคู่)
    new_node["title"] = node.get("title") or node.get("text") or ""
    
    # 2. เอา paragraphs มาด้วย
    new_node["paragraphs"] = as_list(node.get("paragraphs"))
    
    # 3. แปลง children เป็น items (และทำ Recursive)
    # หน้าเว็บ chapter_5.js ใช้ 'children' สำหรับโหนดลูก
    # แต่ doc_chapter3.py และ walk_item_tree ใช้ 'items'
    raw_children = node.get("children") or node.get("items") or []
    new_node["items"] = [normalize_ch5_node(child) for child in raw_children]
    
    return new_node

def doc_chapter5(
    sections_any: Any,  # รับค่าแบบรวม [Intro, Section1, Section2...] จาก View
    *,
    media_root: str = "",
    start_page=None
) -> Document:
    
    # ---------- เตรียมเอกสาร ----------
    doc = doc_setup()

    # หัวกระดาษบท
    add_center_paragraph(doc, "บทที่ 5", bold=True, font_size=18)
    add_center_paragraph(doc, "สรุปผล อภิปรายผล และข้อเสนอแนะ", bold=True, font_size=18)
    
    # ปรับ margin (ถ้าต้องการเหมือนบทอื่นให้เปิดบรรทัดนี้)
    apply_rest_page_margin(doc, top_inch=1.5)

    # ---------- สร้าง Heading Function (เลียนแบบ doc_chapter3.py) ----------
    # กำหนดระยะย่อหน้าและความหนาตามลำดับชั้น 5.x.x
    heading_func = make_heading_tap_func_map(
        level_tap_cm={
            1: 0.00,  # 2.x
            2: 0.75,  # 2.x.x
            3: 1.75,  # 2.x.x.x
            4: 3.15,  # 2.x.x.x.x
            5: 4.80,  # level 5 (ก) ข) ... ) ปรับได้
        },
        level_bold={
            1: True,
            2: False,
            3: False,
            4: False,
            5: False,
        },
        alpha_level=5,
        fallback_left_cm=0.0,
    )

    # เตรียมตัวแปรนับรูป (เผื่อใช้ในอนาคต)
    pic_counter = [0]
    seen_pics = set()

    # [แก้ไขสำคัญ] ไม่ใช้ sections_doc_safe() เพราะมันจะลบ children ของบทที่ 5 ทิ้ง
    # เราจะใช้ข้อมูล sections_any โดยตรง (เพราะเราแก้ไข View ให้ส่ง Raw JSON มาแล้ว)
    all_sections = sections_any if isinstance(sections_any, list) else []

    # ---------------- ส่วนที่ 0: บทนำ (ไม่มีเลขหัวข้อ) ----------------
    if len(all_sections) > 0:
        intro_sec = all_sections[0]
        # ย่อหน้าบทนำ
        for p in as_list(intro_sec.get("paragraphs") or intro_sec.get("body_paragraphs")):
            s = t(p)
            if s:
                add_wrapped_paragraph(doc, s, n=95, custom_tap=0.75, disth=True)
        
        # หัวข้อย่อยในบทนำ (ถ้ามี)
        intro_items = as_list(intro_sec.get("subnodes") or intro_sec.get("items"))
        if intro_items:
            # ใช้ normalize_ch5_node แปลงโครงสร้างก่อนส่งไปวาด
            clean_intro_items = [normalize_ch5_node(item) for item in intro_items]
            
            walk_item_tree(
                doc,
                section_no="", # บทนำไม่มีเลขนำหน้า
                nodes=clean_intro_items,
                chapter_no=CHAPTER_NO,
                media_root=media_root,
                pic_counter=pic_counter,
                seen_pics=seen_pics,
                heading_func=heading_func,
                body_func=add_body_paragraph_style_1,
            )

    # ---------------- ส่วนที่ 1: เนื้อหาหลัก (5.1, 5.2, ...) ----------------
    # เริ่ม loop ตั้งแต่ index 1 เพราะ 0 คือบทนำ
    for idx in range(1, len(all_sections)):
        sec = all_sections[idx]
        
        # ชื่อหัวข้อหลัก (5.1 ...)
        # ถ้าไม่มี title_no ให้สร้างเอง
        title_no = sec.get("title_no") or f"{CHAPTER_NO}.{idx}"
        title_txt = t(sec.get("title"))
        
        # วาดหัวข้อระดับ 1 (ตัวหนา ชิดซ้าย)
        add_section_heading_level1_style_1(doc, title_no, title_txt)

        # เนื้อหาเกริ่นนำใต้หัวข้อหลัก
        for p in as_list(sec.get("body_paragraphs")):
            s = t(p)
            if s:
                add_intro_caption_paragraph(doc,s)


        # หัวข้อย่อย (Tree)
        # 1. ดึงข้อมูลดิบ (อาจจะเป็น items หรือ children ตามที่ JS ส่งมา)
        raw_items = sec.get("items") or sec.get("mains") or sec.get("children") or []
        
        # 2. **สำคัญ** ใช้ normalize_ch5_node แปลงโครงสร้างให้ walk_item_tree เข้าใจ (recursive)
        clean_items = [normalize_ch5_node(item) for item in raw_items]

        # 3. ส่งเข้า walk_item_tree เพื่อวาดลำดับชั้น 5.x.x.x
        if clean_items:
            walk_item_tree(
                doc,
                section_no=title_no,  # ส่งเลข 5.1 เข้าไปเป็น base
                nodes=clean_items,
                chapter_no=CHAPTER_NO,
                media_root=media_root,
                pic_counter=pic_counter,
                seen_pics=seen_pics,
                heading_func=heading_func,        # ใช้ตัวจัดการย่อหน้า/ตัวหนาที่ประกาศไว้ข้างบน
                body_func=add_body_paragraph_style_1,
            )

    # ใส่เลขหน้า
    add_page_number(doc, start_page=start_page, style='decimal')
    
    return doc

# aliases เพื่อความเข้ากันได้
doc_chapter_5 = doc_chapter5
generate_doc = doc_chapter5