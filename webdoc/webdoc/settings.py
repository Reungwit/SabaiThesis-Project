from pathlib import Path
import os
import sys
import json
from dotenv import load_dotenv
from google.oauth2 import service_account  
load_dotenv()


# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
# ===== MEDIA CONFIG ===== On Local
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles') # หรือโฟลเดอร์ที่ Nginx ชี้ไป

# โฟลเดอร์ต้นทางที่คุณเก็บไฟล์ CSS/JS/Img ไว้
# STATICFILES_DIRS = [
#     BASE_DIR / 'static', 
# ]


STORAGES = {
    "default": {
        "BACKEND": "storages.backends.gcloud.GoogleCloudStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}
# เปิดการใช้งานบีบอัดไฟล์และทำ Caching ของ WhiteNoise
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"
# ===== MEDIA CONFIG ===== On Google Cloud ======

# # การตั้งค่า Google Cloud Storage
GS_BUCKET_NAME = os.getenv('GS_BUCKET_NAME') # ชื่อ Bucket ของคุณ
GS_PROJECT_ID = os.getenv('GS_PROJECT_ID')   # Project ID ของ Google Cloud
# พาธไปยังไฟล์ JSON ของ Service Account 
# settings.py

gs_json_raw = os.getenv('GS_CREDENTIALS_JSON')

if gs_json_raw:
    try:
        # 1. แปลง String JSON เป็น dict ก่อน
        service_account_info = json.loads(gs_json_raw)
        
        # 2. แปลง dict ให้เป็น Credentials Object (จุดที่ต้องแก้)
        GS_CREDENTIALS = service_account.Credentials.from_service_account_info(service_account_info)
        
    except (json.JSONDecodeError, Exception) as e:
        print(f"Error loading GCS Credentials: {e}")
        GS_CREDENTIALS = None
# สั่งให้ Django ใช้ GCS สำหรับไฟล์มีเดีย
DEFAULT_FILE_STORAGE = 'storages.backends.gcloud.GoogleCloudStorage'

# URL สำหรับไฟล์ Static
STATIC_URL = f'https://storage.googleapis.com/{GS_BUCKET_NAME}/static/'
MEDIA_URL = f'https://storage.googleapis.com/{GS_BUCKET_NAME}/media/'
# โฟลเดอร์ที่จะเก็บไฟล์ Static ใน Bucket
GS_STATIC_LOCATION = 'static' 
GS_MEDIA_LOCATION = 'media'

# ข้อจำกัดไฟล์รูปภาพ
ALLOWED_IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
MAX_IMAGE_SIZE_MB = 4




# SECURITY WARNING: keep the secret key used in production secret!
load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY_DJANGO')
# SECRET_KEY = 'django-insecure-rnla5_+u+y^(hb4_9x&zlhqg7!*cj)*(xa-_1l*xwvus-iz)s4'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

# ALLOWED_HOSTS = ['localhost', '127.0.0.1','garnishable-cacciatore-tyler.ngrok-free.dev','.ngrok-free.dev']
# CSRF_TRUSTED_ORIGINS = [
#     "https://garnishable-cacciatore-tyler.ngrok-free.dev",
#     "https://*.ngrok-free.dev",   # เผื่อเปลี่ยนชื่อ subdomain ในอนาคต
# ]
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
ALLOWED_HOSTS = ['*.ondigitalocean.app','webdoc-app-elw6g.ondigitalocean.app']
CSRF_TRUSTED_ORIGINS = [
    "https://webdoc-app-elw6g.ondigitalocean.app",
    "https://*.ondigitalocean.app"
]

# การเพิ่มตารางลงใน ฐานข้อมูล
AUTH_USER_MODEL = 'backend.CustomUser'
# ให้หน้าเดียวกัน (self) ฝัง iframe ได้
X_FRAME_OPTIONS = 'SAMEORIGIN'
CSP_FRAME_ANCESTORS = ("'self'",) 


LOGIN_URL = 'login'          # ใช้โดย @login_required
LOGIN_REDIRECT_URL = 'index' 



AUTHENTICATION_BACKENDS = [
    'webdoc.backend.auth_backends.EmailBackend',
    'django.contrib.auth.backends.ModelBackend',
]


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'webdoc.backend',
    'storages',
    
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # 'webdoc.backend.security.CSPMiddleware',
     'whitenoise.middleware.WhiteNoiseMiddleware',
]

ROOT_URLCONF = 'webdoc.backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'webdoc.backend.context_processors.turnstile'
            ],
        },
    },
]

WSGI_APPLICATION = 'webdoc.webdoc.wsgi.application'
# ความปลอดภัย
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False  # ต้องเป็น False เพื่อให้ JavaScript (getCookie) อ่านค่าได้
CSRF_COOKIE_SAMESITE = 'Lax'
SECURE_CONTENT_TYPE_NOSNIFF = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Reset pass sys
# สำหรับ Dev/Test (แสดงลิงก์รีเซ็ตใน Terminal ไม่ต้องใช้อีเมลจริง)
# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
# ตั้งค่าการส่งอีเมลจริงผ่าน Gmail SMTP
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
PASSWORD_RESET_TIMEOUT = 600 #10นาที


load_dotenv() # โหลดค่าจากไฟล์ .env
EMAIL_HOST_USER = os.getenv('EMAIL_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_PASS')
# Cloudflare 
TURNSTILE_SITE_KEY = os.getenv('SITE_KEY')  
TURNSTILE_SECRET_KEY = os.getenv('SECRET_KEY') 
# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases
#  ---------------------On local ---------------------------

# DATABASES = { 
#     'default': {
#         'ENGINE': 'django.db.backends.mysql',  # ถ้าใช้ pymysql ให้ใช้เป็น 'django.db.backends.mysql'
#         'NAME': 'doc_db',  
#         'USER': 'root',
#         'PASSWORD': '1234',
#         'HOST': 'localhost',
#         'PORT': '3306',
#     }
# }
#  ------------------------------------------------
load_dotenv() # โหลดค่าจากไฟล์ .env
DATABASES = {
    'default': {
        'ENGINE': 'mysql.connector.django',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASS'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT'),
        
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/




# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'




