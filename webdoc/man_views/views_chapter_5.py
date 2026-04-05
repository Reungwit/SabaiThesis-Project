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
from django_ratelimit.decorators import ratelimit


# [แก้ไข] Import
from . import views_contents
from backend.security import verify_turnstile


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
@ratelimit(key='ip', rate='10/m', method='POST', block=True)

def chapter_5_view(request):
    user = request.user
    row = Chapter5.objects.filter(user=user).order_by('-updated_at').first()
    db_intro = (row.intro_th if row else '') or ''
    db_sections = row.sections_json if (row and isinstance(row.sections_json, list)) else []

    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip()
        intro_body = _one_paragraph(request.POST.get('intro_body') or '')
        raw_json = request.POST.get('chapter5_json', '')
        chapter_title_in = request.POST.get('chapter_title', 'สรุปผล อภิปรายผล และข้อเสนอแนะ').strip()
        deep_format_in = request.POST.get('deep_format', 'numbered').strip()

        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     start_page = views_contents.get_specific_chapter_start_page(request.user, 5)
        #     return render(request, 'chapter_5.html', {
        #         'initial': {'intro_body': db_intro, 'chapter5_json': db_sections},
        #         'start_page': start_page,
        #         'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
        #         'turnstile_error': 'กรุณายืนยันตัวตนก่อน'
        #     })

        if action == 'save':
            try:
                sections_in = json.loads(raw_json or '[]')
                if not isinstance(sections_in, list): sections_in = []
            except json.JSONDecodeError: sections_in = []

            Chapter5.objects.update_or_create(
                user=user,
                defaults={
                    'intro_th': json.dumps({'text': intro_body, 'chapter_title': chapter_title_in, 'deep_format': deep_format_in}, ensure_ascii=False),
                    'sections_json': sections_in,
                    'updated_at': timezone.now(),
                }
            )
            
            start_page = request.POST.get("start_page")
            views_contents.save_specific_chapter_start_page(request.user, 5, start_page)
            
            messages.success(request, '💾 บันทึกข้อมูลบทที่ 5 เรียบร้อยแล้ว')
            return render(request, 'chapter_5.html', {
                'initial': {'chapter_title': chapter_title_in, 'intro_body': intro_body, 'chapter5_json': sections_in},
                'start_page': start_page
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
            # 1. เตรียมข้อมูลบทนำ
            raw_intro = request.POST.get('intro_body') or ''
            try:
                intro_json = json.loads(raw_intro)
                paras = intro_json.get('paragraphs', [])
                # ถ้า intro มาเป็น json ให้ต่อ string
                intro_body = "\n\n".join(paras)
                # ถ้ามี subnodes ใน intro ก็เก็บไว้ด้วย (ส่งไปทั้งก้อน)
                intro_full_data = intro_json 
            except: 
                intro_body = raw_intro
                intro_full_data = {'paragraphs': [raw_intro]}

            start_page = views_contents.get_specific_chapter_start_page(request.user, 5)
            if not intro_body.strip(): 
                intro_body = db_intro
                # ถ้าใช้ db_intro ต้องลอง parse json ดูเผื่อใน db เป็น json
                try:
                    intro_full_data = json.loads(db_intro) if db_intro else {}
                except:
                    intro_full_data = {'paragraphs': [db_intro]}

            # 2. เตรียมข้อมูลเนื้อหา (จุดที่แก้ปัญหา)
            # ถ้ามี raw_json (จากการกด save/submit) ให้ใช้ raw_json เป็นหลัก
            # ถ้าไม่มี ให้ใช้ db_sections
            source_data = raw_json if raw_json and raw_json.strip() else db_sections

            # [สำคัญมาก] แปลง String JSON ให้เป็น Python List (ถ้าจำเป็น)
            # ห้ามใช้ sections_db_from_ui() เด็ดขาด เพราะมันจะลบลูกข่ายทิ้ง
            if isinstance(source_data, str):
                try:
                    body_sections = json.loads(source_data)
                except json.JSONDecodeError:
                    body_sections = []
            elif isinstance(source_data, list):
                body_sections = source_data
            else:
                body_sections = []

            # รวม Intro เป็น section แรก (เพื่อให้ doc_chapter5 จัดการทีเดียว)
            # สร้างโครงสร้าง intro ให้เหมือน section อื่นๆ เพื่อความง่าย
            intro_section = {
                "title": CH5_TITLES[0], # บทนำ
                "paragraphs": intro_full_data.get('paragraphs', []), # text ย่อหน้า
                "subnodes": intro_full_data.get('subnodes', []),     # 5.x ในบทนำ
                "items": intro_full_data.get('items', [])            # เผื่อมี
            }
            
            # รวมลิสต์ส่งไปให้ doc_chapter5
            sections_for_doc = [intro_section] + body_sections
            
            # เรียกฟังก์ชันสร้างเอกสาร
            doc = doc_chapter5(
                sections_for_doc, 
                media_root=settings.MEDIA_ROOT, 
                start_page=start_page, 
                chapter_title=chapter_title_in,
                deep_format=deep_format_in
            )
            
            buf = BytesIO()
            doc.save(buf)
            buf.seek(0)
            return FileResponse(buf, as_attachment=True, filename='chapter5.docx', content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

    # ดึง chapter_title จาก intro_th (JSON)
    db_chapter_title = 'สรุปผล อภิปรายผล และข้อเสนอแนะ'
    db_intro_display = db_intro
    try:
        parsed = json.loads(db_intro) if isinstance(db_intro, str) else db_intro
        if isinstance(parsed, dict):
            db_chapter_title = parsed.get('chapter_title', db_chapter_title)
            db_deep_format = parsed.get('deep_format', 'numbered')
            db_intro_display = parsed.get('text', '')
    except (json.JSONDecodeError, TypeError):
        pass

    start_page = views_contents.get_specific_chapter_start_page(request.user, 5)
    return render(request, 'chapter_5.html', {
        'initial': {
            'chapter_title': db_chapter_title,
            'deep_format': db_deep_format if 'db_deep_format' in locals() else 'numbered',
            'intro_body': (db_intro_display if (db_intro_display or db_sections) else ''),
            'chapter5_json': (db_sections if isinstance(db_sections, list) else []),
        },
        'start_page': start_page,
        'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
    })