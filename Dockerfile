FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app 

RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev gcc \
    && apt-get clean

WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt gunicorn whitenoise

COPY . /app/

RUN mkdir -p /app/webdoc/webdoc && \
    touch /app/webdoc/__init__.py && \
    touch /app/webdoc/webdoc/__init__.py

# รวบรวมไฟล์ img ก่อนเริ่มงาน
RUN python webdoc/manage.py collectstatic --noinput

EXPOSE 8080

CMD ["gunicorn", "webdoc.wsgi:application", "--bind", "0.0.0.0:8080"]