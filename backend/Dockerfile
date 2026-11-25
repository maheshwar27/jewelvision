
# Use Python 3.13
FROM python:3.13-slim

# Set the working directory
WORKDIR /app/backend

# Install the runtime library required by PyTorch
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy Python dependencies
COPY backend/requirements.txt ./requirements.txt

# Install Python packages using TLS 1.2 during build
RUN set -eux; \
    printf '%s\n' \
        'openssl_conf = openssl_init' \
        '' \
        '[openssl_init]' \
        'ssl_conf = ssl_sect' \
        '' \
        '[ssl_sect]' \
        'system_default = system_default_sect' \
        '' \
        '[system_default_sect]' \
        'MinProtocol = TLSv1.2' \
        'MaxProtocol = TLSv1.2' \
        > /tmp/openssl-tls12.cnf; \
    OPENSSL_CONF=/tmp/openssl-tls12.cnf \
        python -m pip install --no-cache-dir \
        --timeout=120 \
        --retries=10 \
        --extra-index-url https://download.pytorch.org/whl/cpu \
        torch==2.13.0 torchvision==0.28.0+cpu; \
    OPENSSL_CONF=/tmp/openssl-tls12.cnf \
        python -m pip install --no-cache-dir \
        --timeout=120 \
        --retries=10 \
        -r requirements.txt; \
    rm -f /tmp/openssl-tls12.cnf

# Copy backend application code
COPY backend/app ./app

# Copy dataset ingestion script
COPY backend/ingest_dataset.py ./ingest_dataset.py

# Hugging Face model cache
ENV HF_HOME=/root/.cache/huggingface

# Expose the FastAPI port
EXPOSE 8000

# Start the FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
