FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for ReportLab (fonts, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose port for FastAPI (Cloud Run sets PORT env var)
EXPOSE 8080

# Run Uvicorn, binding to the PORT environment variable
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
