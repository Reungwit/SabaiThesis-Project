# man_views/views_chapter_5.py
from __future__ import annotations
import json
from io import BytesIO
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import render
from django.utils import timezone
from backend.models import Chapter5
from man_doc.doc_chapter5 import doc_chapter5, DEFAULT_TITLES as CH5_TITLES
from man_doc.doc_function import sections_db_from_ui

# [แก้ไข] Import
from . import views_contents

DEFAULT_TITLES = ['สรุปผลการดำเนินงาน', 'อภิปรายผล', 'ข้อเสนอแนะ']

def _one_paragraph(text: str) -> str:
    if not isinstance(text, str): return ''
    return ' '.join(text.replace('\r\n', '\n').split())

def _build_ch5_document(doc_ch5_func, intro_body, sections_for_doc):
    try: return doc_ch5_func(intro_body, sections_for_doc)
    except TypeError: pass
    try: return doc_ch5_func(sections_for_doc)
    except TypeError: pass
    try: return doc_ch5_func(sections_for_doc, intro_body=intro_body)
    except TypeError: pass
    try: return doc_ch5_func(intro_body=intro_body, sections_json=sections_for_doc)
    except TypeError: return doc_ch5_func(sections_json=sections_for_doc)

@login_required
def chapter_5_view(request):
    user = request.user
    row = Chapter5.objects.filter(user=user).order_by('-updated_at').first()
    db_intro = (row.intro_th if row else '') or ''
    db_sections = row.sections_json if (row and isinstance(row.sections_json, list)) else []

    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip()
        intro_body = _one_paragraph(request.POST.get('intro_body') or '')
        raw_json = request.POST.get('chapter5_json', '')

        if action == 'save':
            try:
                sections_in = json.loads(raw_json or '[]')
                if not isinstance(sections_in, list): sections_in = []
            except json.JSONDecodeError: sections_in = []

            Chapter5.objects.update_or_create(
                user=user,
                defaults={
                    'intro_th': intro_body,
                    'sections_json': sections_in,
                    'updated_at': timezone.now(),
                }
            )
            
            start_page = request.POST.get("start_page")
            views_contents.save_specific_chapter_start_page(request.user, 5, start_page)
            
            messages.success(request, '💾 บันทึกข้อมูลบทที่ 5 เรียบร้อยแล้ว')
            return render(request, 'chapter_5.html', {
                'initial': {'intro_body': intro_body, 'chapter5_json': sections_in},
                'start_page': start_page # [แก้ไข] ส่งกลับไป
            })

        elif action == 'get_data':
            messages.info(request, '🔄 ดึงข้อมูลล่าสุดเรียบร้อยแล้ว')
            # [แก้ไข] ดึงเลขหน้า
            start_page = views_contents.get_specific_chapter_start_page(request.user, 5)
            return render(request, 'chapter_5.html', {
                'initial': {'intro_body': db_intro, 'chapter5_json': db_sections},
                'start_page': start_page
            })

        elif action == 'generate_docx':
            raw_intro = request.POST.get('intro_body') or ''
            try:
                intro_json = json.loads(raw_intro)
                paras = intro_json.get('paragraphs', [])
                intro_body = "\n\n".join(paras)
            except: intro_body = raw_intro
            
            if not intro_body.strip(): intro_body = db_intro
            ui_source = raw_json or db_sections
            body_sections = sections_db_from_ui(ui_source, default_titles=CH5_TITLES, first_section_mode='body')
            intro_section = {"title": CH5_TITLES[0], "body": intro_body, "paragraphs": intro_body.split("\n\n"), "mains": []}
            sections_for_doc = [intro_section] + body_sections
            doc = doc_chapter5(sections_for_doc, media_root=settings.MEDIA_ROOT)
            buf = BytesIO()
            doc.save(buf)
            buf.seek(0)
            return FileResponse(buf, as_attachment=True, filename='chapter5.docx', content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

        messages.info(request, 'ยังไม่รองรับการทำงานนี้')
        return render(request, 'chapter_5.html', {'initial': {'intro_body': '', 'chapter5_json': []}})

    # GET
    # [แก้ไข] ดึงเลขหน้าบทที่ 5
    start_page = views_contents.get_specific_chapter_start_page(request.user, 5)
    return render(request, 'chapter_5.html', {
        'initial': {
            'intro_body': (db_intro if (db_intro or db_sections) else ''),
            'chapter5_json': (db_sections if isinstance(db_sections, list) else []),
        },
        'start_page': start_page
    })