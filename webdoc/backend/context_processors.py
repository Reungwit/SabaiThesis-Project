# context_processors.py
from django.conf import settings

def turnstile(request):
    # ส่งค่านี้ไปให้ทุก Template ในระบบ
    return {'turnstile_site_key': settings.TURNSTILE_SITE_KEY}