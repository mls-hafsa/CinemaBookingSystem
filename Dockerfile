FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 LUMI_ENV=production LUMI_DB=/data/lumi.db
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt && mkdir /data
COPY backend backend
COPY models models
COPY web/dist web/dist
CMD ["sh","-c","exec python -m uvicorn backend.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
