# man_doc/doc_chapter1.py
from typing import List, Dict, Any

from docx import Document
from docx.shared import Pt, Inches, Cm
from man_doc.doc_function import *

CHAPTER_NO = 1
TITLE_PT = 20
LINE_LEN = 99999
FIRSTLINE_CM = 0.75


def _convert_recursive(mains: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    ⭐ แปลง mains → items แบบ recursive (รองรับ 5 ระดับ)
    mains = [
        {"text": "A", "subs": [...]},
        ...
    ]
    → items = [
        {"text": "A", "children":[...]},
        ...
    ]
    """
    out = []
    for m in mains:
        if not isinstance(m, dict):
            continue

        node = {"text": t(m.get("text")), "children": []}

        subs = as_list(m.get("subs"))
        for s in subs:
            if isinstance(s, str):
                node["children"].append({"text": t(s), "children": []})
            elif isinstance(s, dict):
                # รองรับ subs ที่ซ้อนเป็น dict
                node["children"].append({
                    "text": t(s.get("text")),
                    "children": _convert_recursive(s.get("subs") or [])
                })

        out.append(node)
    return out


def doc_chapter1(intro_body: str, sections_json: List[Dict[str, Any]], media_root="") -> Document:
    """
    บทที่ 1 (เวอร์ชันใหม่ ใช้ logic ใกล้เคียงบทที่ 2)
    - intro_body : ข้อความบทนำ (ก่อนหัวข้อ 1.1)
    - sections_json : โครงจาก UI/DB แบบเดียวกับที่เก็บในตาราง doc_chapter_1
        [
          {
            "title": "ความเป็นมาและความสำคัญของปัญหา",
            "paragraphs": [...],
            "items": [...]
          },
          {
            "title": "วัตถุประสงค์ของการวิจัย",
            "body": "",
            "items": [
              {"text": "...", "children":[ ... ]}
            ]
          },
          ...
        ]
    """

    # ----------------- Setup -----------------
    doc = doc_setup()
    add_center_paragraph(doc, "บทที่ 1", bold=True, font_size=TITLE_PT)
    add_center_paragraph(doc, "บทนำ", bold=True, font_size=TITLE_PT)
    apply_rest_page_margin(doc, top_inch=1.5)

    doc.add_paragraph()

    # ====================== บทนำ (ก่อนหัวข้อ 1.1) ======================
    intro_paras = [p.strip() for p in (intro_body or "").replace("\r\n", "\n").split("\n\n") if p.strip()]
    for para in intro_paras:
        add_wrapped_paragraph(doc, para, n=LINE_LEN, disth=True, custom_tap=FIRSTLINE_CM)

    doc.add_paragraph()

    # ====================== Heading Map (1.x, 1.x.x, ... ก) ) ======================
    heading_func = make_heading_tap_func_map(
        level_tap_cm={
            1: 0.00,  # 1.x
            2: 0.75,  # 1.x.x
            3: 1.95,  # 1.x.x.x
            4: 3.35,  # 1.x.x.x.x
            5: 5.05,  # ก) ข) ...
        },
        level_bold={1: True, 2: False, 3: False, 4: False, 5: False},
        alpha_level=5,        # level 5 ใช้ ก) ข) ...
        fallback_left_cm=0.0,
    )

    pic_counter = [0]
    seen_pics = set()

    sections = sections_json if isinstance(sections_json, list) else []

    # ====================== วาดหัวข้อทั้งหมด ======================
    for idx, sec in enumerate(sections):
        if not isinstance(sec, dict):
            continue

        sec_no = f"{CHAPTER_NO}.{idx + 1}"       # 1.1, 1.2, ...
        sec_title = t(sec.get("title"))
        add_section_heading_level1_style_1(doc, sec_no, sec_title)

        # ---------- หัวข้อแรก (1.1) : ใช้ paragraphs ใน sections_json ----------
        if idx == 0:
            paras: List[str] = []

            if isinstance(sec.get("paragraphs"), list):
                for p in sec["paragraphs"]:
                    s = t(p if isinstance(p, str) else (p.get("text") if isinstance(p, dict) else ""))
                    if s:
                        paras.append(s)
            else:
                # เผื่อกรณีเก็บเป็น body string
                body0 = t(sec.get("body"))
                if body0:
                    paras = [pp.strip() for pp in body0.replace("\r\n", "\n").split("\n\n") if pp.strip()]

            for p in paras:
                add_wrapped_paragraph(doc, p, n=LINE_LEN, disth=True, custom_tap=FIRSTLINE_CM)

        # ---------- หัวข้อถัดไป (1.2, 1.3, ...) ----------
        else:
            body = t(sec.get("body"))
            if body:
                add_body_paragraph_style_1(doc, body)

            # ต้นไม้หัวข้อย่อย ใช้ items/children แบบบทที่ 2
            items = as_list(sec.get("items"))
            if items:
                walk_item_tree(
                    doc,
                    sec_no,
                    items,
                    chapter_no=CHAPTER_NO,
                    media_root=media_root,
                    pic_counter=pic_counter,
                    seen_pics=seen_pics,
                    heading_func=heading_func,
                    body_func=add_body_paragraph_style_1,
                    # ตอนนี้บทที่ 1 ยังไม่ใช้คำอธิบายใต้รูปเลยใส่ lambda เปล่า ๆ ไว้
                    caption_func=lambda *_args, **_kwargs: None,
                )

        doc.add_paragraph()

    return doc
