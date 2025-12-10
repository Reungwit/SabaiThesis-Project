# backend/security.py

class CSPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # ===== กำหนดนโยบาย CSP =====
        csp = (
            "default-src 'self'; "
            # JS: อนุญาต Cloudflare
            "script-src 'self' https://cdnjs.cloudflare.com https://challenges.cloudflare.com; "
            # CSS: อนุญาต Cloudflare
            "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://challenges.cloudflare.com; "
            # รูป: เพิ่ม https เพื่อความชัวร์
            "img-src 'self' data: https://challenges.cloudflare.com; "
            # ฟอนต์
            "font-src 'self' https://cdnjs.cloudflare.com https://fonts.googleapis.com https://fonts.gstatic.com data:; "
            # [สำคัญ 1] connect-src: ต้องอนุญาตให้ส่ง API ไปตรวจสอบ Cloudflare
            "connect-src 'self' https://challenges.cloudflare.com; "
            # [สำคัญ 2] frame-src: ต้องอนุญาตให้โหลด iframe widget ของ Cloudflare
            "frame-src 'self' https://challenges.cloudflare.com; "
            # frame-ancestors: คือใครเอาเว็บเราไปแปะได้ (ปกติ Cloudflare ไม่เอาเราไปแปะ ให้เหลือแค่ self พอ)
            "frame-ancestors 'self'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            )
        # เทสก่อนโดยไม่บล็อคจริง 
        # response['Content-Security-Policy-Report-Only'] = csp

        # ใช้งานจริง (บล็อคตาม CSP)
        response['Content-Security-Policy'] = csp

        return response
