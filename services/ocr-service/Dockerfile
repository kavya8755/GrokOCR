FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY services/_shared /app/services/_shared
RUN pip install -e /app/services/_shared
COPY services/ocr-service /app/services/ocr-service
WORKDIR /app/services/ocr-service
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8004"]

