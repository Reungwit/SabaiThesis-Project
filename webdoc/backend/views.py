from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, FileResponse, JsonResponse ,HttpResponseForbidden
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
import requests
from io import BytesIO
from django.contrib.auth.views import PasswordResetView
from django_ratelimit.decorators import ratelimit
import base64

from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.utils.html import strip_tags
from django.contrib.auth import get_user_model

# Forms / Models
from .forms import RegisterForm, LoginForm
from .models import *
   
from backend.models import BackendCustomUser

from man_doc.doc_cover import doc_cover_th, doc_cover_en, doc_cover_sec
from man_doc.doc_abstract_ack import doc_abstract_ack
from man_doc.doc_refer import doc_refer
from man_doc.doc_chapter5 import doc_chapter5
from man_doc.doc_chapter1 import doc_chapter1
from man_doc.doc_certificate import doc_certificate

from man_doc.doc_chapter3 import doc_chapter3 as generate_doc_ch3


# ====== imports from man_views (helpers ที่แยกออก) ======
# [แก้ไข] ตัด backend ออก เช่นกัน [cite: 2025-12-07]
from man_views.views_current_user_id import current_user_id
from man_views.views_is_intro_ok_check import is_intro_ok_check
from man_views.views_authors_from_intro import authors_from_intro as _authors_from_intro

from man_views.views_format_dates_for_doc import format_dates_for_doc
from man_views.views_collect_references import collect_references_from_post

# ---------------- บทที่ 1 ถึง 5 ----------------
from man_views.views_chapter_1 import chapter_1_view as chapter_1_view_logic
from man_views.views_chapter_2 import chapter_2_view as chapter_2_view_logic
from man_views.views_chapter_3 import chapter_3_view as chapter_3_view_logic
from man_views.views_chapter_4 import chapter_4_view as chapter_4_view_logic
from man_views.views_chapter_5 import chapter_5_view as chapter_5_view_logic

#---------------- ประวัติผู้วิจัย / สารบัญ ---------------
from man_views.views_researcher import researcher_view as researcher_view_logic
from man_views.views_contents import contents_view as contents_view_logic

# การบันทึกและโหลด Reference
from man_views.views_save_refs import (
    save_websites_from_refs,
    save_books_from_refs,
    save_article_books_from_refs,
    save_multimedia_from_refs,
    save_journal_articles_from_refs,
    save_db_articles_from_refs,
    save_conf_proceedings_from_refs,
    save_conf_presentations_from_refs,
    save_newspaper_articles_from_refs,
)

from man_views.views_initial_refs import (
    initial_refs_web_from_db,
    initial_books_from_db,
    initial_refs_article_book_from_db,
    initial_refs_multimedia_from_db,
    initial_refs_journal_article_from_db,
    initial_refs_db_article_from_db,
    initial_refs_conf_proceedings_from_db,
    initial_refs_conf_presentation_from_db,
    initial_refs_newspaper_article_from_db,
)

from man_views.views_collect_references import (
    collect_references_from_post,
    normalize_ref_order,
)
# =======================================================

# --- Turnstile verification ---
# ใช้ backend. โดยตรงเพื่อให้สอดคล้องกับส่วนอื่นๆ
from backend.security import verify_turnstile

class CustomPasswordResetView(PasswordResetView):
    template_name = 'password_reset_form.html' # ชื่อไฟล์ template ของคุณ

    def post(self, request, *args, **kwargs):
        # 1. รับค่า Token ที่ส่งมาจากหน้าบ้าน
        turnstile_token = request.POST.get('cf-turnstile-response')

        # 2. ส่งไปตรวจสอบกับ Cloudflare
        if turnstile_token:
            verify_url = 'https://challenges.cloudflare.com/turnstile/v0/siteverify'
            data = {
                'secret': settings.TURNSTILE_SECRET_KEY, # หรือใส่ String รหัสลับตรงนี้
                'response': turnstile_token,
                'remoteip': request.META.get('REMOTE_ADDR')
            }
            response = requests.post(verify_url, data=data)
            result = response.json()

            # 3. ถ้าตรวจสอบผ่าน (Success) -> ให้ทำงานต่อตามปกติ
            if result.get('success'):
                return super().post(request, *args, **kwargs)
        
        # 4. ถ้าไม่ผ่าน หรือไม่ได้ติ๊ก -> ให้กลับไปหน้าเดิมพร้อม Error
        form = self.get_form()
        return render(request, self.template_name, {
            'form': form,
            'turnstile_error': 'กรุณายืนยันตัวตนว่าไม่ใช่บอท (Captcha Failed)'
        })

    # ส่ง Site Key ไปให้ Template ใช้
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['turnstile_site_key'] = settings.TURNSTILE_SITE_KEY 
        return context

# รายการนามสกุลไฟล์ตามที่ Microsoft Word รองรับจากรูปภาพ
ALLOWED_IMAGE_EXTS = {
    '.emf', '.wmf', '.jpg', '.jpeg', '.jfif', '.jpe', '.png', 
    '.bmp', '.dib', '.rle', '.gif', '.emz', '.wmz', '.tif', 
    '.tiff', '.svg', '.ico', '.heif', '.heic', '.hif', '.avif', '.webp'
}
MAX_IMAGE_SIZE_MB = 5

def validate_image_file(image_file):
    """เวอร์ชันที่ยืดหยุ่นกว่า: คืนค่า (True/False, ข้อความ Error)"""
    ext = os.path.splitext(image_file.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        return False, f"ไม่รองรับไฟล์ {ext} (ใช้ได้เฉพาะ: {', '.join(ALLOWED_IMAGE_EXTS)})"
    
    max_size = MAX_IMAGE_SIZE_MB * 1024 * 1024
    if image_file.size > max_size:
        return False, f"ไฟล์ใหญ่เกินกำหนด (ไม่เกิน {MAX_IMAGE_SIZE_MB} MB)"
        
    return True, None


def update_json_pics_path(data, filename, saved_path, saved_url):
    """ฟังก์ชันค้นหาและแทนที่ชื่อไฟล์ชั่วคราวด้วย Path และ URL จริงใน JSON"""
    if isinstance(data, list):
        for item in data:
            update_json_pics_path(item, filename, saved_path, saved_url)
    elif isinstance(data, dict):
        # ตรวจสอบ Key 'temp_filename' ที่ส่งมาจาก JS
        if data.get('temp_filename') == filename:
            data['pic_path'] = saved_path
            data['pic_url'] = saved_url
        for key in data:
            update_json_pics_path(data[key], filename, saved_path, saved_url)

# ---------------- Basic pages ----------------
from django.contrib.auth import login, authenticate
from .forms import RegisterForm
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
@never_cache
def register_view(request):
    context = {'turnstile_site_key': settings.TURNSTILE_SITE_KEY}
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        # 1. ตรวจสอบ Turnstile
        if not verify_turnstile(request):
            context['form'] = form
            context['turnstile_error'] = 'กรุณายืนยันตัวตน (Captcha Failed)'
            return render(request, 'register.html', context)
        if form.is_valid():
            # 1) สร้าง user แบบยังไม่เปิดใช้งาน จนกว่าจะยืนยันอีเมล
            user = form.save(commit=False)
            user.is_active = False
            user.save()

            # 2) สร้าง Token และลิงก์ยืนยันอีเมล
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            verification_link = request.build_absolute_uri(
                reverse('verify_email', kwargs={'uidb64': uid, 'token': token})
            )

            # 3) ส่งอีเมล
            subject = 'ยืนยันตัวตนสำหรับการลงทะเบียน - SabaiThesis'
            html_message = render_to_string('email/verification_email.html', {
                'user': user,
                'verification_link': verification_link,
            })
            plain_message = strip_tags(html_message)
            from_email = settings.EMAIL_HOST_USER
            to = user.email

            try:
                send_mail(subject, plain_message, from_email, [to], html_message=html_message)
                print(f"[AUTH] Sending email verification to {to}")
            except Exception as e:
                # Log email failure
                print(f"[AUTH] Failed to send email to {to}: {e}")
                # Rollback user creation to allow retry
                user.delete()
                error_detail = str(e)
                return render(request, 'registration_error.html', {'error_detail': error_detail})

            # 4) เปลี่ยนเส้นทางไปหน้าให้ยืนยัน พร้อมแนบลิงก์ไปด้วย
            return render(request, 'verification_sent.html', {
                'email': user.email,
                'verification_link': verification_link
            })
    else:
        form = RegisterForm()

    context['form'] = form
    return render(request, 'register.html', context)


def verify_email_view(request, uidb64, token):
    User = get_user_model()
    print(f"[AUTH] Verifying email: uidb64={uidb64}, token={token}")
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
        print(f"[AUTH] Found user: {user.email} (ID: {user.pk}, is_active: {user.is_active})")
    except (TypeError, ValueError, OverflowError, User.DoesNotExist) as e:
        user = None
        print(f"[AUTH] User not found or decode error: {e}")

    token_valid = False
    if user is not None:
        token_valid = default_token_generator.check_token(user, token)
        print(f"[AUTH] Token valid: {token_valid}")

    if user is not None and token_valid:
        user.is_active = True
        user.save()
        messages.success(request, '')
        print(f"[AUTH] Email verified successfully for {user.email}")
        return redirect('login')
    else:
        print(f"[AUTH] Verification failed for user={user}")
        return render(request, 'verification_invalid.html')


@ratelimit(key='ip', rate='10/m', method='POST', block=True)
@never_cache
def login_view(request):
    # ส่ง Site Key ไปหน้าเว็บเสมอ
    context = {'turnstile_site_key': settings.TURNSTILE_SITE_KEY}

    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        
        # 1. ตรวจสอบ Turnstile ก่อน
        if not verify_turnstile(request):
            # ถ้าไม่ผ่าน ให้แจ้ง Error กลับไป
            context['form'] = form
            context['turnstile_error'] = 'กรุณายืนยันตัวตน (Captcha Failed)'
            return render(request, 'login.html', context)
        if form.is_valid():
            user = form.get_user()
            if not request.POST.get('remember_me'):
                # ถ้าไม่ติ๊ก ให้ session หมดอายุเมื่อปิด browser
                request.session.set_expiry(0)
            else:
               request.session.set_expiry(1209600) #2สัปดาห์
            login(request, user)
            return redirect('index')
    else:
        form = LoginForm()
        
    context['form'] = form
    return render(request, 'login.html', context)



def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
@ratelimit(key='ip', rate='100/m', block=True)
@never_cache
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
    return render(request, 'about.html')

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

@ratelimit(key='ip', rate='100/m', block=True)
@never_cache
def home_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    return render(request, 'home.html')

def terms_view(request):
    return render(request, "legal/terms_of_use.html")

def privacy_view(request):
    return render(request, "legal/privacy_policy.html")

def contents_view(request):
    return contents_view_logic(request)



# ---------------- บทคัดย่อ + กิตติกรรมประกาศ ----------------
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
@login_required
def abstract_ack_view(request):
    user = request.user
    initial = {}

    if request.method == 'POST':
        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     return render(request, 'abstract_ack.html', {
        #         'initial': {},
        #         'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
        #         'turnstile_error': 'กรุณายืนยันตัวตนก่อน'
        #     })
        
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
            'abstract_th_json': abstract_data.abstract_th_json, 
            'abstract_en_json': abstract_data.abstract_en_json,
            'acknowledgement_json': abstract_data.acknow_json,
        })
    except DocAbstract.DoesNotExist:
        pass

    return render(request, 'abstract_ack.html', {
        'initial': initial,
        'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
    })


# ---------------- ใบรับรอง ----------------
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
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
        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     cert = DocIntroduction.objects.filter(user=user).first()
        #     initial = {
        #         'comm_dean': cert.comm_dean if cert else '',
        #         'comm_prathan': cert.comm_prathan if cert else '',
        #         'comm_first': cert.comm_first if cert else '',
        #         'comm_sec': cert.comm_sec if cert else '', 
        #     }
        #     return render(request, 'certificate.html', {
        #         'initial': initial,
        #         'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
        #         'turnstile_error': 'กรุณายืนยันตัวตนก่อน'
        #     })
        
        if action == 'save_certificate':
            def get_comm_value(name):
                val = (request.POST.get(name) or '').strip()
                if val == 'others':
                    return (request.POST.get(f'{name}_manual') or '').strip()
                return val

            form_data = {
                'comm_dean': get_comm_value('comm_dean'),
                'comm_prathan': get_comm_value('comm_prathan'),
                'comm_first': get_comm_value('comm_first'),
                'comm_sec': get_comm_value('comm_sec'),
            }
            DocIntroduction.objects.update_or_create(user=user, defaults=form_data)
            messages.success(request, 'บันทึกข้อมูลกรรมการเรียบร้อยแล้ว')
            return redirect('certificate')

        elif action == 'generate_certificate':
            obj, created = DocIntroduction.objects.update_or_create(
                user_id=uid,
            )
            if not is_intro_ok_check(obj):
                messages.warning(request, 'กรุณากรอกข้อมูลอย่างน้อย: ชื่อโครงงาน (TH/EN) และชื่อผู้จัดทำอย่างน้อย 1 คน')
                return redirect(reverse('project_setup'))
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

    # Prep advisor lists for "Others" logic
    advisors_qs = Advisor.objects.all().order_by('name_th')
    unique_depts = Advisor.objects.exclude(dept_th__isnull=True).exclude(dept_th='').values_list('dept_th', flat=True).distinct().order_by('dept_th')
    advisors_list = list(advisors_qs.values('name_th', 'name_en', 'dept_th'))
    advisors_json = json.dumps(advisors_list, ensure_ascii=False)
    advisors_th_list_lower = [a['name_th'].lower() for a in advisors_list]

    def check_other(val):
        if not val: return False
        return val.lower() not in advisors_th_list_lower

    is_other_dean = check_other(initial.get('comm_dean'))
    is_other_prathan = check_other(initial.get('comm_prathan'))
    is_other_first = check_other(initial.get('comm_first'))
    is_other_sec = check_other(initial.get('comm_sec'))

    return render(request, 'certificate.html', {
        'initial': initial,
        'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
        'advisors': advisors_qs,
        'advisors_json': advisors_json,
        'unique_depts': unique_depts,
        'is_other_dean': is_other_dean,
        'is_other_prathan': is_other_prathan,
        'is_other_first': is_other_first,
        'is_other_sec': is_other_sec,
    })


# ---------------- บรรณานุกรม ----------------
def build_initial_refs_from_db(user_obj):
    refs=[]
    refs += initial_refs_web_from_db(user_obj)
    refs += initial_books_from_db(user_obj)
    refs += initial_refs_article_book_from_db(user_obj)
    refs += initial_refs_multimedia_from_db(user_obj)
    refs += initial_refs_journal_article_from_db(user_obj)
    refs += initial_refs_db_article_from_db(user_obj)
    refs += initial_refs_conf_proceedings_from_db(user_obj)
    refs += initial_refs_conf_presentation_from_db(user_obj)
    refs += initial_refs_newspaper_article_from_db(user_obj)

    # ให้ ref_count = 1..N แบบ deterministic
    for idx, r in enumerate(refs, start=1):
        r["ref_count"] = idx

    return refs

@login_required
def refer_view(request):
    bk_user = BackendCustomUser.objects.get(user_id=request.user.user_id)

    if request.method == 'POST':
        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อน (Captcha Failed)')
        #     refs = build_initial_refs_from_db(bk_user)
        #     return render(request, "refer.html", {
        #         "initial_refs_json": json.dumps(refs, ensure_ascii=False),
        #         "turnstile_site_key": settings.TURNSTILE_SITE_KEY,
        #         "turnstile_error": 'กรุณายืนยันตัวตนก่อน'
        #     })
        
        action = request.POST.get("action")
        raw_refs = collect_references_from_post(request)

        # ใช้ลำดับจาก UI เป็นจริง
        references = normalize_ref_order(raw_refs)

        if action == 'save_refer':

            # บันทึกลงฐานข้อมูลตามประเภท
            save_websites_from_refs(bk_user, references)
            save_books_from_refs(bk_user, references)
            save_article_books_from_refs(bk_user, references)
            save_multimedia_from_refs(bk_user, references)
            save_journal_articles_from_refs(bk_user, references)
            save_db_articles_from_refs(bk_user, references)
            save_conf_proceedings_from_refs(bk_user, references)
            save_conf_presentations_from_refs(bk_user, references)
            save_newspaper_articles_from_refs(bk_user, references)

            messages.success(request, "บันทึกข้อมูลสำเร็จ")

            # แสดงผลข้อมูล “ที่เพิ่งบันทึก” ทันที
            return render(request, "refer.html", {
                "initial_refs_json": json.dumps(references, ensure_ascii=False)
            })

        if action == 'generate_refer':
            # บันทึกข้อมูลก่อน generate
            save_websites_from_refs(bk_user, references)
            save_books_from_refs(bk_user, references)
            save_article_books_from_refs(bk_user, references)
            save_multimedia_from_refs(bk_user, references)
            save_journal_articles_from_refs(bk_user, references)
            save_db_articles_from_refs(bk_user, references)
            save_conf_proceedings_from_refs(bk_user, references)
            save_conf_presentations_from_refs(bk_user, references)
            save_newspaper_articles_from_refs(bk_user, references)

            refs_for_doc = format_dates_for_doc(references)
            doc = doc_refer(refs_for_doc)
            response = HttpResponse(
                content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
            response["Content-Disposition"] = 'attachment; filename="references.docx"'
            doc.save(response)
            return response

    # ------------------
    # GET
    # ------------------
    refs = build_initial_refs_from_db(bk_user)

    # sanitize ค่าที่ JS ต้องการให้ปลอดภัย
    for r in refs:
        # authors
        if "authors" in r and not isinstance(r["authors"], list):
            r["authors"] = []

        # title
        if "title" in r and r["title"] is None:
            r["title"] = ""

        if "article_title" in r and r["article_title"] is None:
            r["article_title"] = ""

        if "journal_name" in r and r["journal_name"] is None:
            r["journal_name"] = ""

        if "book_title" in r and r["book_title"] is None:
            r["book_title"] = ""

        if "publisher" in r and r["publisher"] is None:
            r["publisher"] = ""

        if "city_print" in r and r["city_print"] is None:
            r["city_print"] = ""

        if "url" in r and r["url"] is None:
            r["url"] = ""

    return render(request, "refer.html", {
        "initial_refs_json": json.dumps(refs, ensure_ascii=False),
        "turnstile_site_key": settings.TURNSTILE_SITE_KEY,
    })


# ---------------- Project Setup ----------------
def _parse_lines_to_list(text):
    if not text:
        return []
    return [line.strip() for line in text.splitlines() if line.strip()]

@transaction.atomic
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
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
                    'authors_th': authors_th,
                    'authors_en': authors_en,
                })
            else:
                initial.update({
                    'authors_th': [],
                    'authors_en': [],
                })
            advisors_qs = Advisor.objects.all().order_by('name_th')
            unique_depts = Advisor.objects.exclude(dept_th__isnull=True).exclude(dept_th='').values_list('dept_th', flat=True).distinct().order_by('dept_th')
            
            # ปรับการดึงค่าจาก Object โดยตรง (ใช้ .name_th แทน ['name_th'])
            advisors_th_list = [a.name_th.strip() for a in advisors_qs]
            advisors_th_list_lower = [name.lower() for name in advisors_th_list]
            
            # Detect "Others" state for POST re-render
            current_adv_post = (initial.get('advisor_th') or '').strip()
            current_coadv_post = (initial.get('coadvisor_th') or '').strip()
            is_other_adv_post = bool(current_adv_post and current_adv_post.lower() not in advisors_th_list_lower)
            is_other_coadv_post = bool(current_coadv_post and current_coadv_post.lower() not in advisors_th_list_lower)

            return render(request, 'project_setup.html', {
                'initial': initial, 
                'advisors': advisors_qs, # เปลี่ยนจาก advisors_list เป็น advisors_qs
                'advisors_th_list': advisors_th_list,
                'unique_depts': unique_depts,
                'is_other_advisor': is_other_adv_post,
                'is_other_coadvisor': is_other_coadv_post,
            })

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

            advisor_th = (request.POST.get('advisor_th') or '').strip()
            advisor_en = (request.POST.get('advisor_en') or '').strip()
            if advisor_th == 'others':
                advisor_th = (request.POST.get('advisor_th_manual') or '').strip()
            else:
                # [LOG 2026-04-04] Auto-pulling advisor_en from Master Data
                adv_obj = Advisor.objects.filter(name_th=advisor_th).first()
                if adv_obj:
                    advisor_en = adv_obj.name_en

            coadvisor_th = (request.POST.get('coadvisor_th') or '').strip()
            coadvisor_en = (request.POST.get('coadvisor_en') or '').strip()
            if coadvisor_th == 'others':
                coadvisor_th = (request.POST.get('coadvisor_th_manual') or '').strip()
            else:
                # [LOG 2026-04-04] Auto-pulling coadvisor_en from Master Data
                coadv_obj = Advisor.objects.filter(name_th=coadvisor_th).first()
                if coadv_obj:
                    coadvisor_en = coadv_obj.name_en

            defaults = {
                'name_pro_th': (request.POST.get('name_pro_th') or '').strip(),
                'name_pro_en': (request.POST.get('name_pro_en') or '').strip(),
                'dep_th': (request.POST.get('dep_th') or '').strip(),
                'dep_en': (request.POST.get('dep_en') or '').strip(),
                'school_y_BE': to_int(request.POST.get('school_y_BE')),
                'school_y_AD': to_int(request.POST.get('school_y_AD')),
                'advisor_th': advisor_th,
                'advisor_en': advisor_en,
                'coadvisor_th': to_json_primitive_str(coadvisor_th),
                'coadvisor_en': to_json_primitive_str(coadvisor_en),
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
                # 1. ดึง URL ของหน้าปัจจุบันที่ผู้ใช้อยู่ (Referer)
                referer = request.META.get('HTTP_REFERER', '')
                
                # 2. ดึง Path ของหน้า Index (สมมติว่าชื่อ URL pattern คือ 'index')
                index_path = reverse('index') 

                # 3. ตรวจสอบว่า Referer มี Path ของ Index อยู่หรือไม่
                if index_path in referer:
                    # กรณี: อยู่หน้า index อยู่แล้ว -> ส่ง Context ไปบอกให้เปิด Iframe Project Setup
                    context = {
                        'show_project_setup': True, # ตัวแปรนี้จะใช้ใน Template
                        'project_setup_url': '/project-setup/' # URL ที่จะโหลดใน iframe
                    }
                    return render(request, 'index.html', context)
                else:
                    # กรณี: มาจากหน้าอื่น -> โหลดหน้า index ปกติ
                    return HttpResponse('<script>window.top.location.href = "/";</script>')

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

    advisors_qs = Advisor.objects.all().order_by('name_th')
    unique_depts = Advisor.objects.exclude(dept_th__isnull=True).exclude(dept_th='').values_list('dept_th', flat=True).distinct().order_by('dept_th')
            
    # ปรับการดึงค่าจาก Object โดยตรง (ใช้ .name_th แทน ['name_th'])
    advisors_th_list = [a.name_th.strip() for a in advisors_qs]
    advisors_th_list_lower = [name.lower() for name in advisors_th_list]
            
            # Detect "Others" state for POST re-render
    current_adv_post = (initial.get('advisor_th') or '').strip()
    current_coadv_post = (initial.get('coadvisor_th') or '').strip()
    is_other_adv_post = bool(current_adv_post and current_adv_post.lower() not in advisors_th_list_lower)
    is_other_coadv_post = bool(current_coadv_post and current_coadv_post.lower() not in advisors_th_list_lower)

    return render(request, 'project_setup.html', {
                'initial': initial, 
                'advisors': advisors_qs, # เปลี่ยนจาก advisors_list เป็น advisors_qs
                'advisors_th_list': advisors_th_list,
                'unique_depts': unique_depts,
                'is_other_advisor': is_other_adv_post,
                'is_other_coadvisor': is_other_coadv_post,
            })


# ---------------- Manage DOC ----------------
@login_required
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def manage_doc_index_view(request):
    uid = getattr(request.user, 'pk', None)
    if not uid:
        messages.error(request, "กรุณาเข้าสู่ระบบก่อน")
        return redirect('login')

    if request.method == 'POST':
        # ตรวจสอบ Turnstile ก่อน
        # if not verify_turnstile(request):
        #     messages.error(request, 'กรุณายืนยันตัวตนก่อนดาวน์โหลด')
        #     return render(request, 'manage_doc_index.html', {
        #         'turnstile_site_key': settings.TURNSTILE_SITE_KEY,
        #         'turnstile_error': 'กรุณายืนยันตัวตนก่อนดาวน์โหลด'
        #     })
        
        action = (request.POST.get('action') or '').strip()

        intro = DocIntroduction.objects.filter(user_id=uid).first()
        if not intro:
            messages.error(request, "ยังไม่มีข้อมูลโครงงาน กรุณากรอกข้อมูลที่ตั้งค่าข้อมูลโครงงาน ก่อน")
            return render(request, 'project_setup.html', {})

        project_name_th = intro.name_pro_th or ""
        project_name_en = intro.name_pro_en or ""
        dep_th = intro.dep_th or ""
        dep_en = intro.dep_en or ""
        author1_th, author2_th, author1_en, author2_en = _authors_from_intro(intro)

        academic_year_be = intro.school_y_BE or 0
        academic_year_for_en = academic_year_be  # doc_cover_en แปลง ค.ศ. ภายในแล้ว

        if action == 'generate_cover_th':
            obj, created = DocIntroduction.objects.update_or_create(
                user_id=uid,
            )
            if not is_intro_ok_check(obj):
                messages.warning(request, 'กรุณากรอกข้อมูลอย่างน้อย: ชื่อโครงงาน (TH/EN) และชื่อผู้จัดทำอย่างน้อย 1 คน')
                return redirect(reverse('project_setup'))
            doc = doc_cover_th(project_name_th, project_name_en,
                               author1_th, author2_th,
                               author1_en, author2_en,
                               academic_year_be, dep_th)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_th.docx'
            doc.save(resp)
            return resp

        elif action == 'generate_cover_en':
            obj, created = DocIntroduction.objects.update_or_create(
                user_id=uid,
            )
            if not is_intro_ok_check(obj):
                messages.warning(request, 'กรุณากรอกข้อมูลอย่างน้อย: ชื่อโครงงาน (TH/EN) และชื่อผู้จัดทำอย่างน้อย 1 คน')
                return redirect(reverse('project_setup'))
            doc = doc_cover_en(project_name_th, project_name_en,
                               author1_th, author2_th,
                               author1_en, author2_en,
                               academic_year_for_en, dep_en)
            resp = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            resp['Content-Disposition'] = 'attachment; filename=cover_en.docx'
            doc.save(resp)
            return resp

        elif action == 'generate_cover_sec':
            obj, created = DocIntroduction.objects.update_or_create(
                user_id=uid,
            )
            if not is_intro_ok_check(obj):
                messages.warning(request, 'กรุณากรอกข้อมูลอย่างน้อย: ชื่อโครงงาน (TH/EN) และชื่อผู้จัดทำอย่างน้อย 1 คน')
                return redirect(reverse('project_setup'))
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

    return render(request, 'manage_doc_index.html', {
        # 'turnstile_site_key': settings.TURNSTILE_SITE_KEY
    })
    
from django.contrib.auth import update_session_auth_hash
from .models import *

@login_required
def profile_management_view(request):
    user = request.user
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'update_profile':
            old_password = request.POST.get('old_password')
            new_username = request.POST.get('username')
            new_email = request.POST.get('email')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')

            # 1. ตรวจสอบรหัสผ่านเดิม
            if not user.check_password(old_password):
                messages.error(request, "รหัสผ่านเดิมไม่ถูกต้อง ไม่สามารถแก้ไขข้อมูลได้")
                return redirect('profile')

            # 2. อัปเดตข้อมูลพื้นฐาน
            user.username = new_username
            user.email = new_email

            # 3. ตรวจสอบการเปลี่ยนรหัสผ่านใหม่ (ถ้ามี)
            if new_password:
                if new_password == confirm_password:
                    user.set_password(new_password)
                    user.save()
                    # อัปเดต Session เพื่อให้ไม่ต้อง Login ใหม่หลังเปลี่ยนรหัส
                    update_session_auth_hash(request, user)
                    messages.success(request, "เปลี่ยนรหัสผ่านและข้อมูลส่วนตัวสำเร็จ")
                else:
                    messages.error(request, "รหัสผ่านใหม่ไม่ตรงกัน")
                    return redirect('profile')
            else:
                user.save()
                messages.success(request, "อัปเดตข้อมูลส่วนตัวสำเร็จ")
            
            return redirect('profile')

    return render(request, 'profile.html', {'user': user})

import json
import re
from django.db import transaction
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage

# --- ฟังก์ชันช่วย (Helper Functions) ---

def delete_images_from_json(rows):
    """แกะ Path รูปภาพจาก JSON และลบออกจาก Storage (รับ QuerySet ของบทต่างๆ)"""
    if not rows.exists():
        return

    for row in rows:
        # รวมฟิลด์ที่มีโอกาสเก็บรูปภาพ (ตรวจสอบชื่อฟิลด์ให้ตรงกับ Model)
        contents = [
            getattr(row, 'intro_body', None),
            getattr(row, 'sections_json', None),
            getattr(row, 'tb_sections_json', None)
        ]
        
        for content in contents:
            if content:
                try:
                    # แปลงเป็น string เพื่อค้นหา path (รองรับทั้ง JSONField และ TextField)
                    json_str = json.dumps(content) if not isinstance(content, str) else content
                    
                    # Regex ค้นหา Path รูปภาพ user_X/chY/filename
                    image_paths = re.findall(r'user_\d+/ch\d+/[^"\s]+', json_str)
                    
                    for path in image_paths:
                        clean_path = path.strip('"').strip("'")
                        if default_storage.exists(clean_path):
                            default_storage.delete(clean_path)
                except Exception as e:
                    print(f"Error deleting image file: {e}")

def delete_all_references(bk_user):
    """ฟังก์ชันสำหรับลบข้อมูลบรรณานุกรมทั้งหมดที่ผูกกับ BackendCustomUser"""
    from .models import (
        RefWebsite, RefBook, RefArticleBook, RefMultimedia,
        RefJournalArticle, RefDbArticle, RefConfProceedings,
        RefConfPresentation, RefNewspaperArticle
    )
    ref_models = [
        RefWebsite, RefBook, RefArticleBook, RefMultimedia,
        RefJournalArticle, RefDbArticle, RefConfProceedings,
        RefConfPresentation, RefNewspaperArticle
    ]
    for model in ref_models:
        model.objects.filter(user=bk_user).delete()

# --- Main View ---

@login_required
def delete_user_data_view(request):
    """ระบบลบข้อมูล แยกตามส่วน หรือลบทั้งหมด พร้อมลบไฟล์ใน Cloud Storage"""
    if request.method != 'POST':
        return redirect('profile')

    user = request.user
    password = request.POST.get('confirm_delete_password')
    target = request.POST.get('delete_target', 'all') 

    # 1. ยืนยันรหัสผ่านก่อนดำเนินการ
    if not user.check_password(password):
        messages.error(request, "รหัสผ่านไม่ถูกต้อง ไม่สามารถลบข้อมูลได้")
        return redirect('profile')

    try:
        with transaction.atomic():
            # ดึง ID จาก CustomUser (ใช้ user_id ตามที่คุณกำหนด)
            current_uid = user.user_id 
            
            # เตรียมข้อมูล BackendCustomUser สำหรับลบ References
            from backend.models import BackendCustomUser
            try:
                bk_user = BackendCustomUser.objects.get(user_id=current_uid)
            except BackendCustomUser.DoesNotExist:
                bk_user = None

            # --- ส่วนที่ 1: จัดการลบไฟล์รูปภาพ (ต้องทำก่อนลบ Record ใน DB) ---
            from .models import DocChapter2, DocChapter3, DocChapter4
            
            image_map = {
                'chapter2': DocChapter2,
                'chapter3': DocChapter3,
                'chapter4': DocChapter4,
            }

            for key, model in image_map.items():
                if target in ['all', key]:
                    delete_images_from_json(model.objects.filter(user=user))

            # --- ส่วนที่ 2: ลบ Record ใน Database แยกตามเงื่อนไข ---
            from .models import (
                DocIntroduction, DocAbstract, DocChapter1, Chapter5,
                DocResearch, DocContents
            )

            # ลบตามเงื่อนไขที่เลือก
            if target in ['all', 'intro']:
                DocIntroduction.objects.filter(user=user).delete()
            
            if target in ['all', 'abstract']:
                DocAbstract.objects.filter(user=user).delete()
            
            if target in ['all', 'chapter1']:
                DocChapter1.objects.filter(user=user).delete()
            
            if target in ['all', 'chapter2']:
                DocChapter2.objects.filter(user=user).delete()
            
            if target in ['all', 'chapter3']:
                DocChapter3.objects.filter(user=user).delete()
            
            if target in ['all', 'chapter4']:
                DocChapter4.objects.filter(user=user).delete()
            
            if target in ['all', 'chapter5']:
                Chapter5.objects.filter(user=user).delete()
            
            if target in ['all', 'researcher']:
                DocResearch.objects.filter(user=user).delete()

            if target == 'all':
                DocContents.objects.filter(user=user).delete()

            # ลบส่วนบรรณานุกรม (References)
            if target in ['all', 'references']:
                if bk_user:
                    delete_all_references(bk_user)
                    if target == 'references':
                        messages.success(request, "ลบข้อมูลบรรณานุกรมทั้งหมดเรียบร้อยแล้ว")
                elif target == 'references':
                    messages.info(request, "ไม่พบข้อมูลบรรณานุกรมที่ต้องลบ")

            # แสดงข้อความแจ้งเตือนตามกรณี
            if target == 'all':
                messages.warning(request, "ลบข้อมูลและรูปภาพทั้งหมดเรียบร้อยแล้ว")
            elif target != 'references':
                messages.success(request, f"ลบข้อมูลส่วน {target} สำเร็จ")

    except Exception as e:
        messages.error(request, f"เกิดข้อผิดพลาดในการลบข้อมูล: {str(e)}")

    return redirect('profile')