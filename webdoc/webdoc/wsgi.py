import os
import sys
from pathlib import Path
from django.core.wsgi import get_wsgi_application

# เพิ่มพาธ Root เข้าไปเหมือนใน manage.py
current_path = Path(__file__).resolve().parent.parent
parent_path = current_path.parent
sys.path.insert(0, str(parent_path))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webdoc.webdoc.settings')
# On local
# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webdoc.settings')

application = get_wsgi_application()