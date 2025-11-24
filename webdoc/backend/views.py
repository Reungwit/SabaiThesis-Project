# backend/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, FileResponse, JsonResponse
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.dateparse import parse_date
from django.utils import timezone
from django.views.decorators.clickjacking import xframe_options_exempt
from django.db import transaction, IntegrityError
from django.urls import reverse
from django.conf import settings
from django.core.files.storage import default_storage
from django.views.decorators.cache import never_cache
import json
import re
import copy
import traceback
from io import BytesIO

# Forms / Models
from .forms import RegisterForm, LoginForm
from .models import (
    SpProject, SpProjectAuthor, DocCover, Certificate, RefWebsite, RefBook,
    Chapter5, DocIntroduction, DocAbstract, DocChapter3
)

# DOCX builders
from man_doc.doc_sp_01 import doc_sp_01
from man_doc.doc_cover import doc_cover_th, doc_cover_en, doc_cover_sec
from man_doc.doc_abstract_ack import doc_abstract_ack
from man_doc.doc_refer import doc_refer
from man_doc.doc_chapter5 import doc_chapter5
from man_doc.doc_chapter1 import doc_chapter1
from man_doc.doc_certificate import doc_certificate

from man_doc.doc_chapter3 import doc_chapter3 as generate_doc_ch3


# ====== imports from man_views (helpers ที่แยกออก) ======
from man_views.views_current_user_id import current_user_id as current_user_id
from man_views.views_is_intro_ok_check import is_intro_ok_check
from man_views.views_authors_from_intro import authors_from_intro as _authors_from_intro

# รวม helper อ้างอิง (ตามไฟล์ที่คุณรวม)
from man_views.views_save_refs import save_websites_from_refs, save_books_from_refs
from man_views.views_initial_refs import initial_refs_web_from_db, initial_books_from_db

from man_views.views_format_dates_for_doc import format_dates_for_doc
from man_views.views_collect_references import collect_references_from_post
# ทก01
from man_views.views_sp_project_form import sp_project_form_view as sp_project_form_view_logic
# ---------------- บทที่ 1 ----------------
from man_views.views_chapter_1 import chapter_1_view as chapter_1_view_logic

# ---------------- บทที่ 2  ----------------
from man_views.views_chapter_2 import chapter_2_view as chapter_2_view_logic

# ---------------- บทที่ 3  ----------------
from man_views.views_chapter_3 import chapter_3_view as chapter_3_view_logic
# ---------------- บทที่ 4  ----------------
from man_views.views_chapter_4 import chapter_4_view as chapter_4_view_logic
# ---------------- บทที่ 5  ----------------
from man_views.views_chapter_5 import chapter_5_view as chapter_5_view_logic
#---------------- ประวัติผู้วิจัย ---------------
from man_views.views_researcher import researcher_view as researcher_view_logic

# ========================================================


# ---------------- Basic pages ----------------
from django.contrib.auth import login, authenticate
from django.conf import settings
from .forms import RegisterForm
@never_cache
def register_view(request):
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():

            # 1) สร้าง user
            user = form.save()

            # 2) authenticate ด้วย email (เหมือน login_view)
            email = form.cleaned_data.get("email")
            password = form.cleaned_data.get("password1")

            user = authenticate(request, email=email, password=password)

            # 3) ถ้า authenticate ตรง backend
            if user is not None:
                login(request, user, backend=settings.AUTHENTICATION_BACKENDS[0])
                return redirect('login')

            # ถ้าไม่ผ่าน authenticate → แสดงผล error
            form.add_error(None, "ไม่สามารถเข้าสู่ระบบอัตโนมัติหลังสมัครได้")
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})

@never_cache
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('index')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})



def logout_view(request):
    logout(request)
    return redirect('home')

@never_cache
@login_required
def index(request):
    if not request.user.is_authenticated:
        return redirect('home')
    user = request.user
    intro = DocIntroduction.objects.filter(user=user).first()
    if not intro or not is_intro_ok_check(intro):
        messages.info(request, 'โปรดกรอกข้อมูลเบื้องต้นของโครงงานก่อนเข้าใช้งานในส่วนอื่นๆ')
        return redirect('project_setup')
    return render(request, 'index.html', {})

@login_required
def about(request):
    return render(request, 'index.html')

@login_required
def sp_project_form_view(request):
    return sp_project_form_view_logic(request)

@login_required
def intro_view(request):
    return render(request, 'intro.html')

@login_required
def chapter_1_view(request):
    return chapter_1_view_logic(request)

@login_required
def chapter_2_view(request):
    return chapter_2_view_logic(request)


# ========= บทที่ 3 =========
def safe_parse_list(raw_text, fallback):
    """
    แปลง string JSON -> list อย่างปลอดภัย (ใช้สำหรับบทที่ 3)
    """
    try:
        data = json.loads(raw_text or '[]')
        return data if isinstance(data, list) else (fallback or [])
    except json.JSONDecodeError:
        return fallback or []

@login_required
def chapter_3_view(request):
    return chapter_3_view_logic(request)

@login_required
def chapter_4_view(request):
    return chapter_4_view_logic(request)

@login_required
def chapter_5_view(request):
    return chapter_5_view_logic(request)

@login_required
def researcher_view(request):
    return researcher_view_logic(request)


@never_cache
def home_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'home.html')
def terms_view(request):
    return render(request, "legal/terms_of_use.html")

def privacy_view(request):
    return render(request, "legal/privacy_policy.html")





# ---------------- บทคัดย่อ + กิตติกรรมประกาศ ----------------
@login_required
def abstract_ack_view(request):
    user = request.user
    initial = {}

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'get_data_intro':
            messages.success(request, 'ดึงข้อมูลล่าสุดสำเร็จแล้ว')
            return redirect('abstract_ack_view')

        elif action == 'save_intro':
            form_data = {
                'total_pages': request.POST.get('total_pages') or None,
                'keyword_th': request.POST.get('keyword_th', ''),
                'keyword_en': request.POST.get('keyword_en', ''),
                'abstract_th_json': json.loads(request.POST.get('abstract_th_json', '[]')),
                'abstract_en_json': json.loads(request.POST.get('abstract_en_json', '[]')),
                'acknow_json': json.loads(request.POST.get('acknowledgement_json', '[]')),
            }
            DocAbstract.objects.update_or_create(user=user, defaults=form_data)
            messages.success(request, 'บันทึกข้อมูลเรียบร้อยแล้ว')
            return redirect('abstract_ack_view')

        elif action == 'generate_intro':
            try:
                intro_data = DocIntroduction.objects.get(user=user)
                abstract_data = DocAbstract.objects.get(user=user)

                full_data_for_docx = {
                    'project_name_th': intro_data.name_pro_th,
                    'project_name_en': intro_data.name_pro_en,
                    'major_th': intro_data.dep_th,
                    'major_en': intro_data.dep_en,
                    'advisor_th': intro_data.advisor_th,
                    'advisor_en': intro_data.advisor_en,
                    'coadvisor_th': intro_data.coadvisor_th,
                    'coadvisor_en': intro_data.coadvisor_en,
                    'academic_year_th': intro_data.school_y_BE,
                    'academic_year_en': intro_data.school_y_AD,
                    'student_names': intro_data.student_name or [],

                    'total_pages': abstract_data.total_pages,
                    'keyword_th': abstract_data.keyword_th,
                    'keyword_en': abstract_data.keyword_en,
                    'abstract_th_paragraphs': abstract_data.abstract_th_json,
                    'abstract_en_paragraphs': abstract_data.abstract_en_json,
                    'acknowledgement_paragraphs': abstract_data.acknow_json,
                }
                doc = doc_abstract_ack(full_data_for_docx)
                response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
                response['Content-Disposition'] = 'attachment; filename=abstract_and_acknow.docx'
                doc.save(response)
                return response
            except (DocIntroduction.DoesNotExist, DocAbstract.DoesNotExist):
                messages.error(request, 'ไม่สามารถสร้างไฟล์ได้ เนื่องจากข้อมูลโครงงานหรือบทคัดย่อไม่ครบถ้วน')
                return redirect('abstract_ack_view')

    # GET
    try:
        data_from_introduction = DocIntroduction.objects.get(user=user)
        initial = {
            'project_name_th': data_from_introduction.name_pro_th,
            'project_name_en': data_from_introduction.name_pro_en,
            'major_th': data_from_introduction.dep_th,
            'major_en': data_from_introduction.dep_en,
            'advisor_th': data_from_introduction.advisor_th,
            'advisor_en': data_from_introduction.advisor_en,
            'coadvisor_th': data_from_introduction.coadvisor_th,
            'coadvisor_en': data_from_introduction.coadvisor_en,
            'academic_year_th': data_from_introduction.school_y_BE,
            'academic_year_en': data_from_introduction.school_y_AD,
        }
        initial['student_names'] = data_from_introduction.student_name or []
    except DocIntroduction.DoesNotExist:
        messages.warning(request, 'กรุณากรอกข้อมูลโครงงานในหน้าแรกก่อน')

    try:
        abstract_data = DocAbstract.objects.get(user=user)
        initial.update({
            'total_pages': abstract_data.total_pages,
            'keyword_th': abstract_data.keyword_th,
            'keyword_en': abstract_data.keyword_en,
            'abstract_th_json': json.dumps(abstract_data.abstract_th_json, ensure_ascii=False),
            'abstract_en_json': json.dumps(abstract_data.abstract_en_json, ensure_ascii=False),
            'acknowledgement_json': json.dumps(abstract_data.acknow_json, ensure_ascii=False),
        })
    except DocAbstract.DoesNotExist:
        pass

    return render(request, 'abstract_ack.html', {'initial': initial})


# ---------------- ใบรับรอง ----------------
@login_required
def certificate_view(request):
    user = request.user
    uid = current_user_id(request)
    intro = DocIntroduction.objects.filter(user_id=uid).first()
    if not intro:
        messages.error(request, "ยังไม่มีข้อมูล Project Setup กรุณากรอกก่อน")
        return redirect('project_setup')

    action = request.POST.get('action', '')
    initial = {}

    if request.method == 'POST':
        if action == 'save_certificate':
            form_data = {
                'comm_dean': request.POST.get('comm_dean', '').strip(),
                'comm_prathan': request.POST.get('comm_prathan', '').strip(),
                'comm_first': request.POST.get('comm_first', '').strip(),
                'comm_sec': request.POST.get('comm_sec', '').strip(),
            }
            DocIntroduction.objects.update_or_create(user=user, defaults=form_data)
            messages.success(request, 'บันทึกข้อมูลกรรมการเรียบร้อยแล้ว')
            return redirect('certificate')

        elif action == 'generate_certificate':
            project_name_th = intro.name_pro_th or ""
            author1_th, author2_th, author1_en, author2_en = _authors_from_intro(intro)

            cert = DocIntroduction.objects.filter(user=user).first()
            comm_dean = cert.comm_dean if cert else ''
            prathan = cert.comm_prathan if cert else ''
            comm_first = cert.comm_first if cert else ''
            comm_sec = cert.comm_sec if cert else ''

            doc = doc_certificate(project_name_th, author1_th, author2_th, comm_dean, prathan, comm_first, comm_sec)
            buf = BytesIO()
            doc.save(buf)
            buf.seek(0)
            return FileResponse(buf, as_attachment=True, filename='Certificate.docx')
    
    
    try:
        cert = DocIntroduction.objects.get(user=user)
        initial = {
                    'comm_dean': cert.comm_dean,
                    'comm_prathan': cert.comm_prathan,
                    'comm_first': cert.comm_first,
                    'comm_sec': cert.comm_sec,
                }
        
    except DocIntroduction.DoesNotExist:
                messages.info(request, 'ยังไม่มีข้อมูล')
            

    return render(request, 'certificate.html', {'initial': initial})


# ---------------- บรรณานุกรม ----------------
@login_required
def refer_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        references = collect_references_from_post(request)

        if action == 'save_refer':
            save_websites_from_refs(request.user, references)
            save_books_from_refs(request.user, references)

            initial_refs = initial_refs_web_from_db(request.user) + initial_books_from_db(request.user)
            ctx = {'initial_refs_json': json.dumps(initial_refs, ensure_ascii=False)}
            messages.success(request, f'บันทึกข้อมูลสำเร็จ {len(initial_refs)} รายการ')
            return render(request, 'refer.html', ctx)

        if action == 'generate_refer':
            save_websites_from_refs(request.user, references)
            save_books_from_refs(request.user, references)
            refs_for_doc = format_dates_for_doc(references)
            doc = doc_refer(refs_for_doc)
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            )
            response['Content-Disposition'] = 'attachment; filename=references.docx'
            doc.save(response)
            return response

        if action == 'get_data':
            initial_refs = initial_refs_web_from_db(request.user) + initial_books_from_db(request.user)
            ctx = {'initial_refs_json': json.dumps(initial_refs, ensure_ascii=False)}
            return render(request, 'refer.html', ctx)

    return render(request, 'refer.html')


# ---------------- Project Setup ----------------
def _parse_lines_to_list(text):
    if not text:
        return []
    return [line.strip() for line in text.splitlines() if line.strip()]

@transaction.atomic
def project_setup_view(request):
    uid = current_user_id(request)
    if not uid:
        return render(request, 'project_setup.html', {
            'initial': {'error': 'ไม่พบ user_id กรุณาเข้าสู่ระบบหรือลองใหม่'}
        })

    intro = DocIntroduction.objects.filter(user_id=uid).first()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'get_data':
            initial = {}
            if intro:
                student_name = intro.student_name or {}
                authors_th = student_name.get('th', []) if isinstance(student_name, dict) else []
                authors_en = student_name.get('en', []) if isinstance(student_name, dict) else []

                def to_str(v):
                    if v is None:
                        return ''
                    if isinstance(v, (list, dict)):
                        try:
                            return ', '.join(v) if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
                        except Exception:
                            return json.dumps(v, ensure_ascii=False)
                    return str(v)

                initial.update({
                    'name_pro_th': intro.name_pro_th or '',
                    'name_pro_en': intro.name_pro_en or '',
                    'dep_th': intro.dep_th or '',
                    'dep_en': intro.dep_en or '',
                    'school_y_BE': intro.school_y_BE or '',
                    'school_y_AD': intro.school_y_AD or '',
                    'advisor_th': intro.advisor_th or '',
                    'advisor_en': intro.advisor_en or '',
                    'coadvisor_th': to_str(intro.coadvisor_th),
                    'coadvisor_en': to_str(intro.coadvisor_en),
                    'authors_th_json': json.dumps(authors_th, ensure_ascii=False),
                    'authors_en_json': json.dumps(authors_en, ensure_ascii=False),
                    'authors_th': authors_th,
                    'authors_en': authors_en,
                })
            else:
                initial.update({
                    'authors_th_json': '[]',
                    'authors_en_json': '[]',
                    'authors_th': [],
                    'authors_en': [],
                })
            return render(request, 'project_setup.html', {'initial': initial})

        elif action == 'save_setup':
            authors_th, authors_en = [], []
            for i in range(1, 4):
                th = (request.POST.get(f'name_author_th_{i}', '') or '').strip()
                en = (request.POST.get(f'name_author_en_{i}', '') or '').strip()
                if th or en:
                    authors_th.append(th)
                    authors_en.append(en)

            student_name = {'th': authors_th, 'en': authors_en}

            def to_int(v):
                v = (v or '').strip()
                return int(v) if v.isdigit() else None

            def to_json_primitive_str(v):
                v = (v or '').strip()
                if not v:
                    return None
                return v

            defaults = {
                'name_pro_th': (request.POST.get('name_pro_th') or '').strip(),
                'name_pro_en': (request.POST.get('name_pro_en') or '').strip(),
                'dep_th': (request.POST.get('dep_th') or '').strip(),
                'dep_en': (request.POST.get('dep_en') or '').strip(),
                'school_y_BE': to_int(request.POST.get('school_y_BE')),
                'school_y_AD': to_int(request.POST.get('school_y_AD')),
                'advisor_th': (request.POST.get('advisor_th') or '').strip(),
                'advisor_en': (request.POST.get('advisor_en') or '').strip(),
                'coadvisor_th': to_json_primitive_str(request.POST.get('coadvisor_th')),
                'coadvisor_en': to_json_primitive_str(request.POST.get('coadvisor_en')),
                'student_name': student_name,
            }

            obj, created = DocIntroduction.objects.update_or_create(
                user_id=uid,
                defaults=defaults
            )

            if not is_intro_ok_check(obj):
                messages.warning(request, 'กรุณากรอกข้อมูลอย่างน้อย: ชื่อโครงงาน (TH/EN) และชื่อผู้จัดทำอย่างน้อย 1 คน')
                return redirect(reverse('project_setup'))

            messages.success(request, 'บันทึกข้อมูลเรียบร้อยแล้ว กดปุ่มไปยังหน้าถัดไปเพื่อเข้าสู่หน้าหลัก')
            return redirect(reverse('project_setup'))

        elif action == 'go_index':
            return render(request, 'index.html')

    # GET
    initial = {}
    if intro:
        st = intro.student_name or {}
        authors_th = st.get('th', []) if isinstance(st, dict) else []
        authors_en = st.get('en', []) if isinstance(st, dict) else []

        def to_str(v):
            if v is None:
                return ''
            if isinstance(v, (list, dict)):
                try:
                    return ', '.join(v) if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
                except Exception:
                    return json.dumps(v, ensure_ascii=False)
            return str(v)

        initial.update({
            'name_pro_th': intro.name_pro_th or '',
            'name_pro_en': intro.name_pro_en or '',
            'dep_th': intro.dep_th or '',
            'dep_en': intro.dep_en or '',
            'school_y_BE': intro.school_y_BE or '',
            'school_y_AD': intro.school_y_AD or '',
            'advisor_th': intro.advisor_th or '',
            'advisor_en': intro.advisor_en or '',
            'coadvisor_th': to_str(intro.coadvisor_th),
            'coadvisor_en': to_str(intro.coadvisor_en),
            'authors_th_json': json.dumps(authors_th, ensure_ascii=False),
            'authors_en_json': json.dumps(authors_en, ensure_ascii=False),
            'authors_th': authors_th,
            'authors_en': authors_en,
        })
    else:
        initial.update({
            'authors_th_json': '[]',
            'authors_en_json': '[]',
            'authors_th': [],
            'authors_en': [],
        })

    return render(request, 'project_setup.html', {'initial': initial})


# ---------------- Manage DOC ----------------
@login_required
def manage_doc_view(request):
    uid = getattr(request.user, 'pk', None)
    if not uid:
        messages.error(request, "กรุณาเข้าสู่ระบบก่อน")
        return redirect('login')

    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip()

        intro = DocIntroduction.objects.filter(user_id=uid).first()
        if not intro:
            messages.error(request, "ยังไม่มีข้อมูลโครงงาน กรุณากรอกข้อมูลที่หน้า Project Setup ก่อน")
            return render(request, 'manage_doc.html', {})

        project_name_th = intro.name_pro_th or ""
        project_name_en = intro.name_pro_en or ""
        dep_th = intro.dep_th or ""
        dep_en = intro.dep_en or ""
        author1_th, author2_th, author1_en, author2_en = _authors_from_intro(intro)

        academic_year_be = intro.school_y_BE or 0
        academic_year_for_en = academic_year_be  # doc_cover_en แปลง ค.ศ. ภายในแล้ว

        if action == 'generate_cover_th':
            doc = doc_cover_th(project_name_th, project_name_en,
                               author1_th, author2_th,
                               author1_en, author2_en,
                               academic_year_be, dep_th)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_th.docx'
            doc.save(resp)
            return resp

        elif action == 'generate_cover_en':
            doc = doc_cover_en(project_name_th, project_name_en,
                               author1_th, author2_th,
                               author1_en, author2_en,
                               academic_year_for_en, dep_en)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_en.docx'
            doc.save(resp)
            return resp

        elif action == 'generate_cover_sec':
            doc = doc_cover_sec(project_name_th, project_name_en,
                                author1_th, author2_th,
                                author1_en, author2_en,
                                academic_year_be, dep_th)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_sec.docx'
            doc.save(resp)
            return resp

        else:
            messages.error(request, "ไม่พบ action ที่รองรับ")

    return render(request, 'manage_doc.html', {})


@login_required
def manage_doc_index_view(request):
    uid = getattr(request.user, 'pk', None)
    if not uid:
        messages.error(request, "กรุณาเข้าสู่ระบบก่อน")
        return redirect('login')

    if request.method == 'POST':
        action = (request.POST.get('action') or '').strip()

        intro = DocIntroduction.objects.filter(user_id=uid).first()
        if not intro:
            messages.error(request, "ยังไม่มีข้อมูลโครงงาน กรุณากรอกข้อมูลที่หน้า Project Setup ก่อน")
            return render(request, 'manage_doc.html', {})

        project_name_th = intro.name_pro_th or ""
        project_name_en = intro.name_pro_en or ""
        dep_th = intro.dep_th or ""
        dep_en = intro.dep_en or ""
        author1_th, author2_th, author1_en, author2_en = _authors_from_intro(intro)

        academic_year_be = intro.school_y_BE or 0
        academic_year_for_en = academic_year_be  # doc_cover_en แปลง ค.ศ. ภายในแล้ว

        if action == 'generate_cover_th':
            doc = doc_cover_th(project_name_th, project_name_en,
                               author1_th, author2_th,
                               author1_en, author2_en,
                               academic_year_be, dep_th)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_th.docx'
            doc.save(resp)
            return resp

        elif action == 'generate_cover_en':
            doc = doc_cover_en(project_name_th, project_name_en,
                               author1_th, author2_th,
                               author1_en, author2_en,
                               academic_year_for_en, dep_en)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_en.docx'
            doc.save(resp)
            return resp

        elif action == 'generate_cover_sec':
            doc = doc_cover_sec(project_name_th, project_name_en,
                                author1_th, author2_th,
                                author1_en, author2_en,
                                academic_year_be, dep_th)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_sec.docx'
            doc.save(resp)
            return resp

        else:
            messages.error(request, "ไม่พบ action ที่รองรับ")

    return render(request, 'manage_doc_index.html', {})