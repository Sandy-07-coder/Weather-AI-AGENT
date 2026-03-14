FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install OS-level build deps (needed for some Python packages)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (docker layer cache optimisation)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY agent.py .
COPY server.py .

# Render injects $PORT at runtime; default to 8000 for local docker runs
ENV PORT=8000

EXPOSE $PORT

# Use shell form so $PORT is expanded at runtime
CMD uvicorn server:app --host 0.0.0.0 --port $PORT
