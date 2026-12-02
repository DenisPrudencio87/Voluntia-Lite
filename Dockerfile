FROM node:24.21.0-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.13.11-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY scripts/seed_demo.py scripts/seed_demo.py
COPY --from=frontend /build/dist/frontend/browser frontend/dist/frontend/browser
RUN useradd --create-home voluntia && chown -R voluntia:voluntia /app
USER voluntia
EXPOSE 8000
CMD ["sh","-c","exec python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port ${PORT:-8000} --no-proxy-headers"]
