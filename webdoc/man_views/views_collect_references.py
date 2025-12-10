import json

# ============================================================
# 1) ฟังก์ชันหลัก: เก็บข้อมูลจาก POST → Python list
# ============================================================
def collect_references_from_post(request):
    """
    อ่านข้อมูลจาก <input> / <textarea> ที่ชื่อเป็น pattern เช่น:
        ref_type_1, title_1, authors_1[], ref_type_2, ...
    โดย JS จะส่ง references_json ด้วย (ระดับง่ายสุด)
    
    ถ้า references_json มีอยู่ → ใช้ทันที
    ถ้าไม่มี → parse จาก POST ทีละตัว
    """

    # (A) ถ้า JS ส่ง references_json มา → ใช้ทันที
    if "references_json" in request.POST:
        try:
            refs = json.loads(request.POST.get("references_json"))
            if isinstance(refs, list):
                return refs
        except json.JSONDecodeError:
            pass

    # (B) ถ้าไม่ส่ง JSON → parse ทีละ field
    refs = []
    # นับ index card สูงสุดจาก ref_type_*
    all_keys = request.POST.keys()
    indices = []
    for k in all_keys:
        if k.startswith("ref_type_"):
            try:
                idx = int(k.split("_")[2])
                indices.append(idx)
            except:
                pass

    if not indices:
        return []

    max_idx = max(indices)

    for i in range(1, max_idx + 1):
        ref_type = request.POST.get(f"ref_type_{i}")
        if not ref_type:
            continue

        r = {"ref_type": ref_type}

        # อ่าน authors เป็น list
        authors_key = f"authors_{i}"
        authors_list = request.POST.getlist(authors_key)
        r["authors"] = authors_list

        # คีย์ทั่วไปที่ทุกประเภทอาจมี
        fields = [
            "language",
            "title",
            "url",
            "access_date",
            "article_author",
            "article_title",
            "editor",
            "book_title",
            "city_print",
            "publisher",
            "y_print",
            "format",
            "city_prod",
            "y_prod",
            "journal_name",
            "volume_issue",
            "pages",
            "pub_date",
            "presenter",
            "presentation_title",
            "conference_name",
            "conference_date",
            "conference_location",
            "section",
            "page",
            "resource_type",
            "db_update_date"
        ]

        for f in fields:
            v = request.POST.get(f"{f}_{i}")
            if v is not None:
                r[f] = v

        refs.append(r)

    return refs


# ============================================================
# 2) normalize_ref_order — หัวใจของการคงลำดับแบบไม่แทรกมั่ว
# ============================================================
def normalize_ref_order(refs):
    """
    ระบบลำดับรอบเดียว (Round-Based Ordering System)
    - refs เป็น list ที่รับมาจาก JS ที่เรียงลำดับตรงตาม UI แล้ว
    - เรากำหนด ref_count = 1..N ตามลำดับนั้นทันที
    - ใช้สำหรับ POST (save / generate)
    - ทำให้ลำดับไม่มั่ว ไม่สลับ และอิง UI 100%
    """
    new_list = []
    for idx, r in enumerate(refs, start=1):
        r = dict(r)      # clone dict
        r["ref_count"] = idx
        new_list.append(r)
    return new_list