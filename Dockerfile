# ── Stage 1: Build dependencies ──────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /app

# Install build tools for any native extensions
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy and install dependencies into a prefix directory
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ── Stage 2: Production image ─────────────────────────────────────────────────
FROM python:3.12-slim

WORKDIR /app

# Copy installed packages from builder stage
COPY --from=builder /install /usr/locali

# Copy application source code
COPY agent.py .
COPY server.py .
# .env is NOT baked into the image; pass secrets via environment variables at runtime
# e.g. docker run -e GROQ_API_KEY=... or use a .env file with --env-file

EXPOSE 8000

# Run with uvicorn (single worker; scale with replicas / --workers if needed)
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
