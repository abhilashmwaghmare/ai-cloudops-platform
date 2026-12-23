FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app

COPY backend/cost-analysis/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/common ./common
COPY backend/cost-analysis ./cost-analysis

EXPOSE 8003
CMD ["uvicorn", "cost-analysis.main:app", "--host", "0.0.0.0", "--port", "8003"]
