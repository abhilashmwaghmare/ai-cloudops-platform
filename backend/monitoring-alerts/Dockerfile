FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app

COPY backend/monitoring-alerts/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/common ./common
COPY backend/monitoring-alerts ./monitoring-alerts

EXPOSE 8005
CMD ["uvicorn", "monitoring-alerts.main:app", "--host", "0.0.0.0", "--port", "8005"]
