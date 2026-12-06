FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV ENVIRONMENT=production

COPY apps/ai-services/requirements.txt ./requirements.txt

RUN python -m pip install --no-cache-dir --retries 5 --timeout 120 --disable-pip-version-check --index-url https://pypi.org/simple -r requirements.txt

COPY apps/ai-services/ .

EXPOSE 8090

ENV PORT=8090

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
