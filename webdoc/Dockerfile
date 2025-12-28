FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ปรับ PYTHONPATH ให้ชี้ไปที่โฟลเดอร์ที่มี manage.py
ENV PYTHONPATH=/app/webdoc 

RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev gcc \
    && apt-get clean

WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/

# สร้างไฟล์ __init__.py เพื่อให้ Python มองเห็นเป็น Package (ถ้ายังไม่มี)
RUN touch /app/webdoc/__init__.py && \
    touch /app/webdoc/webdoc/__init__.py

# เปลี่ยนจุดทำงาน (WORKDIR) เข้าไปที่ webdoc เพื่อให้เหมือนกับตอนคุณรัน Local
WORKDIR /app/webdoc

RUN python manage.py collectstatic --noinput

EXPOSE 8080


CMD ["gunicorn", "webdoc.wsgi:application", "--bind", "0.0.0.0:8080"]