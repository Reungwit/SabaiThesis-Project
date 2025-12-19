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

# Copy requirement
COPY requirements.txt /app/

RUN pip install -r requirements.txt

# Copy Django project
COPY . /app/

EXPOSE 8000

# CMD ["python", "webdoc/manage.py", "runserver", "0.0.0.0:8000"]
CMD ["gunicorn", "webdoc.backend.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]

