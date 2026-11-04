# Use Python 3.13
FROM python:3.13-slim

# Set the working directory
WORKDIR /app/backend

# Install the runtime library required by PyTorch
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch separately
RUN pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    torch==2.13.0 torchvision==0.28.0+cpu

# Install the remaining Python dependencies from PyPI
COPY backend/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application code
COPY backend/app ./app

# Hugging Face model cache
ENV HF_HOME=/root/.cache/huggingface

# Expose the FastAPI port
EXPOSE 8000

# Start the FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]