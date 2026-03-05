FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# ตั้งค่า PYTHONPATH ให้มองเห็นตำแหน่งปัจจุบัน เพื่อให้ import backend และ webdoc ได้
ENV PYTHONPATH=.

RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev gcc \
    && apt-get clean

WORKDIR /app

# ตอนนี้ไฟล์อยู่ที่ root ของ context แล้ว (เพราะ DO เข้ามาใน /webdoc ให้แล้ว)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ก๊อปปี้ทุกอย่างในโฟลเดอร์ปัจจุบัน (webdoc นอก) ลงไปใน /app
COPY . .

# รัน collectstatic (เรียก manage.py ได้ทันทีเพราะอยู่ที่ระดับเดียวกัน)
RUN python manage.py collectstatic --noinput

EXPOSE 8080

# สั่งรัน Gunicorn ชี้ไปที่โฟลเดอร์ webdoc (ใน) และไฟล์ wsgi.py
# คำสั่งนี้จะตรงกับโครงสร้างที่คุณลบ prefix ออกแล้ว
# CMD ["gunicorn", "webdoc.wsgi:application", "--bind", "0.0.0.0:8080"]

CMD ["gunicorn", "webdoc.wsgi:application", "--bind", "0.0.0.0:9090", "--workers", "3", "--threads", "4", "--timeout", "120"]