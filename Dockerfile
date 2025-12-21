# Base image
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev gcc \
    && apt-get clean
RUN pip install gunicorn
# Create working directory
WORKDIR /app
RUN touch /app/webdoc/__init__.py
RUN touch /app/webdoc/webdoc/__init__.py
ENV PYTHONPATH=/app

# Copy requirement
COPY requirements.txt /app/

RUN pip install -r requirements.txt

# Copy Django project
COPY . /app/

EXPOSE 8080

# รวบรวมไฟล์ static
RUN python webdoc/manage.py collectstatic --noinput
# CMD ["python", "webdoc/manage.py", "runserver", "0.0.0.0:8080"]
CMD ["gunicorn", "webdoc.webdoc.wsgi:application", "--bind", "0.0.0.0:8080"]

