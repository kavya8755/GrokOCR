FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY services/_shared /app/services/_shared
RUN pip install -e /app/services/_shared
COPY services/worker /app/services/worker
WORKDIR /app/services/worker
CMD ["celery", "-A", "worker", "worker", "--loglevel=INFO"]

