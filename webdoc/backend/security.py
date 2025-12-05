# backend/security.py

class CSPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # ===== กำหนดนโยบาย CSP =====
        csp = (
            "default-src 'self'; "
            # JS: อนุญาตสคริปต์จากโดเมนตัวเอง
            # ถ้าคุณมี <script> แบบเขียนในหน้า (inline) ให้คง 'unsafe-inline' ไว้
            "script-src 'self' 'unsafe-inline'; "
            # CSS: อนุญาต style จากตัวเอง และ inline style (เช่น style="..." / <style>...</style>)
            "style-src 'self' 'unsafe-inline'; "
            # รูป: โหลดจากตัวเองและ data URL (เช่น base64)
            "img-src 'self' data:; "
            # ฟอนต์: จากตัวเองและ data URL
            "font-src 'self' data:; "
            # AJAX / fetch / websocket
            "connect-src 'self'; "
            # ป้องกันไม่ให้เว็บคนอื่นเอาเว็บเรามาใส่ใน iframe
            "frame-ancestors 'self'; "
            # จำกัด base URL
            "base-uri 'self'; "
            # จำกัด action ของ form ให้ส่งเฉพาะโดเมนตัวเอง
            "form-action 'self'; "
        )

        # ถ้ายังอยากเทสก่อนโดยไม่บล็อคจริง ให้ใช้ Report-Only:
        # response['Content-Security-Policy-Report-Only'] = csp

        # ใช้งานจริง (บล็อคตาม CSP)
        response['Content-Security-Policy'] = csp

        return response
