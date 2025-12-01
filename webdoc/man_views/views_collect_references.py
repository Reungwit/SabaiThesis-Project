# man_views/views_collect_references.py
# =========================================================
#  เก็บข้อมูลอ้างอิงจาก POST → คืน list(dict)
#  พร้อมป้องกันปัญหา ref_count ว่าง / null / string / เพี้ยน
# =========================================================

import json


def _safe_int(v, fallback=0):
    try:
        return int(v)
    except:
        return fallback


def collect_references_from_post(request):
    """
    รับ references_json จาก refer.html แล้วคืนค่า list ของรายการอ้างอิงทั้งหมด
    รูปแบบแต่ละรายการ:
    {
        "ref_type": "1",
        "ref_count": 1,
        "language": "th",
        ... (fields ตามประเภท)
    }

    จุดสำคัญ:
    - บังคับ ref_count = 1..N จากตำแหน่งจริง
    - กันปัญหา JS พลาด หรือ DOM เพี้ยน
    - คืนค่าแบบพร้อมให้ save_xxx_from_refs() ใช้งาน
    """

    raw = request.POST.get("references_json", "")
    if not raw:
        return []

    try:
        refs = json.loads(raw)
    except:
        return []

    cleaned = []

    # -------------------------------------------------------
    # 1) ทำให้ทุก object มี ref_count = 1..N อย่างแน่นอน
    # -------------------------------------------------------
    for idx, r in enumerate(refs, start=1):

        # ref_type
        ref_type = str(r.get("ref_type") or "").strip()

        # ref_count → ถ้า JS ว่าง → fallback เป็น idx
        ref_count = _safe_int(r.get("ref_count"), fallback=idx)

        # language
        lang = (r.get("language") or "th").strip()

        base = {
            "ref_type": ref_type,
            "ref_count": ref_count,
            "language": lang,
        }

        # ---------------------------------------------------
        # 2) เก็บฟิลด์อื่นตามประเภท โดยไม่ลบข้อมูลออก
        # ---------------------------------------------------
        for k, v in r.items():
            if k in ("ref_type", "ref_count", "language"):
                continue
            base[k] = v

        cleaned.append(base)

    return cleaned
