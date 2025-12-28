FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# ตั้งค่า PYTHONPATH เป็นจุดปัจจุบันเพื่อให้หาโมดูล backend และ webdoc เจอ
ENV PYTHONPATH=.

RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev gcc \
    && apt-get clean

# ทำงานในโฟลเดอร์ /app ของ Container
WORKDIR /app

# เนื่องจาก Source Directory คือ /webdoc ไฟล์ requirements.txt จะอยู่ที่ root ของ context แล้ว
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ก๊อปปี้ทุกอย่างจากโฟลเดอร์ webdoc (นอก) ลงใน /app
COPY . .

# สร้างไฟล์ __init__.py หากยังไม่มี เพื่อความชัวร์ในการ import
RUN touch __init__.py webdoc/__init__.py

# รัน collectstatic (manage.py อยู่ที่ root ของ context แล้ว)
RUN python manage.py collectstatic --noinput

EXPOSE 8080

# สั่งรัน Gunicorn โดยชี้ไปที่ webdoc.wsgi:application 
# (ซึ่งก็คือไฟล์ /app/webdoc/wsgi.py)
CMD ["gunicorn", "webdoc.wsgi:application", "--bind", "0.0.0.0:8080"]