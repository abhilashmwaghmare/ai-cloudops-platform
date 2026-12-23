FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app

COPY backend/ai-intelligence/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/common ./common
COPY backend/ai-intelligence ./ai-intelligence

EXPOSE 8004
CMD ["uvicorn", "ai-intelligence.main:app", "--host", "0.0.0.0", "--port", "8004"]
