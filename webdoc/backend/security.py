import requests
from django.conf import settings

class CSPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # เพิ่ม https://storage.googleapis.com ในจุดที่สำคัญทั้งหมด
        csp = (
            "default-src 'self'; "
            # script-src: อนุญาตโหลดไฟล์ .js จาก Google Cloud และ Cloudflare
            "script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://challenges.cloudflare.com "
            "https://storage.googleapis.com https://effulgent-jelly-3cd660.netlify.app https://webdoc-app-elw6g.ondigitalocean.app; "
            
            # style-src: [สำคัญ] อนุญาตโหลดไฟล์ .css จาก Google Cloud
            "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://challenges.cloudflare.com "
            "https://storage.googleapis.com https://webdoc-app-elw6g.ondigitalocean.app; "
            
            # img-src: [สำคัญ] อนุญาตโหลดรูปภาพจาก Google Cloud
            "img-src 'self' data: https://challenges.cloudflare.com https://storage.googleapis.com; "
            
            # font-src: อนุญาตโหลดฟอนต์
            "font-src 'self' https://cdnjs.cloudflare.com https://fonts.googleapis.com https://fonts.gstatic.com data:; "
            
            # connect-src: อนุญาตให้ส่งข้อมูล/Fetch ไปที่ Google Cloud และ Netlify
            "connect-src 'self' https://challenges.cloudflare.com https://storage.googleapis.com "
            "https://effulgent-jelly-3cd660.netlify.app; "
            
            "frame-src 'self' https://challenges.cloudflare.com; "
            "frame-ancestors 'self'; "
            "base-uri 'self'; "
            "form-action 'self'; "
        )

        # response['Content-Security-Policy'] = csp
        response['Content-Security-Policy-Report-Only'] = csp
        return response

def verify_turnstile(request):
    token = request.POST.get('cf-turnstile-response')
    if not token:
        return False
    verify_url = 'https://challenges.cloudflare.com/turnstile/v0/siteverify'
    data = {
        'secret': settings.TURNSTILE_SECRET_KEY,
        'response': token,
        'remoteip': request.META.get('REMOTE_ADDR')
    }
    try:
        response = requests.post(verify_url, data=data)
        result = response.json()
        return result.get('success', False)
    except:
        return False