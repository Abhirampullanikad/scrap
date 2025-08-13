# 1. Use the official Python base image
FROM python:3.11-slim

# 2. Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Set working directory in the container
WORKDIR /app

# 4. Install system dependencies (for mysqlclient, psycopg2, pillow, lxml, etc.)
RUN apt-get update && apt-get install -y \
    build-essential \
    pkg-config \ 
    libpq-dev \
    default-libmysqlclient-dev \
    libxml2-dev \
    libxslt1-dev \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*
       

# 5. Copy requirements.txt and install Python packages
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy the rest of your Django project
COPY . /app/

# 7. Expose the port Django will run on
EXPOSE 8000

# 8. Run Django with gunicorn
CMD ["gunicorn", "scrap_project.wsgi:application", "--bind", "0.0.0.0:8000"]
