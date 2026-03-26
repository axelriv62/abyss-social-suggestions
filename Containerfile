# Builders
FROM python:3.12-slim-bookworm AS builder

WORKDIR /app
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Runtime
FROM python:3.12-slim-bookworm

RUN useradd -m abyss-social
USER abyss-social

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages

COPY src ./src

ENV PYTHONPATH=/app

CMD ["python", "-m", "fastapi", "run", "src/api.py", "--host", "0.0.0.0", "--port", "8000"]
