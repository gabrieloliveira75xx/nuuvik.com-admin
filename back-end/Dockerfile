FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (mínimo necessário para bcrypt e cryptography)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /tmp/* /var/tmp/*

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and env files
COPY . .

# Ensure .env exists and has correct permissions
RUN if [ ! -f .env ]; then cp env.exemplo .env; fi && \
    chmod 644 .env

# Expose port
EXPOSE 16010

# Command to run the application with optimizations
# Using 6 workers (optimal for I/O-bound FastAPI apps with 12 CPUs available)
# Formula: (2 x CPU cores) + 1, but capped at 6 for this use case
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "16010", "--workers", "6", "--timeout-keep-alive", "10", "--access-log"]
