# webdoc/backend/apps.py
from django.apps import AppConfig

class BackendConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'webdoc.backend' # ชื่อเต็มสำหรับหาโฟลเดอร์
    label = 'backend'       # ชื่อย่อสำหรับอ้างอิง Model (สำคัญมาก)
    def ready(self):
        # ต้อง Import ไฟล์ signals ที่นี่ เพื่อให้ Django เริ่มทำงาน
        import webdoc.backend.signals