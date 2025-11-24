# man_views/views_researcher_profile.py

import io
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render, redirect

from backend.models import DocResearch
from man_doc.doc_researcher import doc_researcher


@login_required
def researcher_view(request):
    user = request.user

    if request.method == "POST":
        action = request.POST.get("action", "save")

        # -------- ดึงจำนวนผู้วิจัยจากฟอร์ม --------
        try:
            count = int(request.POST.get("researcher_count") or "0")
        except ValueError:
            count = 0
        if count < 1:
            count = 1

        # -------- รวมข้อมูลทุกคนลง list --------
        researchers = []

        for i in range(1, count + 1):
            prefix = f"r{i}_"

            name = request.POST.get(prefix + "name", "").strip()
            major = request.POST.get(prefix + "major", "").strip()
            address = request.POST.get(prefix + "address", "").strip()
            phone = request.POST.get(prefix + "phone", "").strip()
            email = request.POST.get(prefix + "email", "").strip()

            # education_i[] -> list
            edu_field_name = f"education_{i}[]"
            education_list = [
                e.strip()
                for e in request.POST.getlist(edu_field_name)
                if e.strip()
            ]

            researchers.append({
                "index": i,
                "name": name,
                "major": major,
                "address": address,
                "phone": phone,
                "email": email,
                "education": education_list,
            })

        info_research = {
            "researcher_count": count,
            "researchers": researchers,
        }

        # -------- บันทึกลง JSON ในตาราง doc_research --------
        DocResearch.objects.update_or_create(
            user=user,
            defaults={"info_research": info_research},
        )

        # -------- แยก action บันทึกเฉยๆ หรือสร้างเอกสาร --------
        if action == "save":
            messages.success(request, "บันทึกข้อมูลประวัติผู้วิจัยเรียบร้อยแล้ว")
            return redirect("researcher")

        if action == "generate_docx":
            # ใช้ info_research ที่เพิ่งบันทึกมาสร้าง docx
            doc = doc_researcher(researchers)
            buf = io.BytesIO()
            doc.save(buf)
            buf.seek(0)

            response = HttpResponse(
                buf.getvalue(),
                content_type=(
                    "application/vnd.openxmlformats-officedocument."
                    "wordprocessingml.document"
                ),
            )
            response["Content-Disposition"] = (
                'attachment; filename="researcher.docx"'
            )
            return response

    # ------------- GET: โหลดข้อมูลมาใส่ initial -------------
    instance = DocResearch.objects.filter(user=user).first()

    if instance and instance.info_research:
        initial = instance.info_research
    else:
        # ค่าเริ่มต้น ถ้ายังไม่เคยกรอก
        initial = {
            "researcher_count": 1,
            "researchers": [
                {
                    "index": 1,
                    "name": "",
                    "major": "",
                    "address": "",
                    "phone": "",
                    "email": "",
                    "education": [""],
                }
            ],
        }

    return render(
        request,
        "researcher.html",
        {"initial": initial},
    )
