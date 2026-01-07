import requests
from django.conf import settings

class CSPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        csp = (
            "default-src 'self'; "
            # Script sources
            "script-src 'self' https://cdnjs.cloudflare.com https://challenges.cloudflare.com "
            "https://storage.googleapis.com https://effulgent-jelly-3cd660.netlify.app https://webdoc-app-elw6g.ondigitalocean.app; "
            
            # แก้ไขจุดนี้: เพิ่ม https://fonts.googleapis.com เพื่อให้โหลด CSS ของ Google Fonts ได้
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com "
            "https://challenges.cloudflare.com https://storage.googleapis.com https://webdoc-app-elw6g.ondigitalocean.app; "
            
            # Image sources
            "img-src 'self' data: blob: https://challenges.cloudflare.com https://storage.googleapis.com https://web-platforms.sfo2.cdn.digitaloceanspaces.com;"
            
            # Font sources (มีครบถ้วนแล้ว)
            "font-src 'self' https://cdnjs.cloudflare.com https://fonts.googleapis.com https://fonts.gstatic.com data:; "
            
            # Connection sources
            "connect-src 'self' https://challenges.cloudflare.com https://storage.googleapis.com "
            "https://effulgent-jelly-3cd660.netlify.app; "
            
            # Frame sources
            "frame-src 'self' https://challenges.cloudflare.com https://web-platforms.sfo2.cdn.digitaloceanspaces.com; "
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