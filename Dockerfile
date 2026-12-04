FROM python:3.13-slim AS builder

WORKDIR /app

ENV PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y \
    --no-install-recommends \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN python -m venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH"

RUN pip install --upgrade pip

# Install CPU-only PyTorch
RUN pip install torch==2.15.0+cpu \
    --index-url https://download.pytorch.org/whl/cpu

# Install remaining project dependencies
RUN pip install -r requirements.txt

RUN pip check

# Verify CPU-only PyTorch
RUN python -c "import torch; assert torch.version.cuda is None; print(torch.__version__)"

# Final runtime image
FROM python:3.13-slim

WORKDIR /app

ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HF_HOME=/app/model_cache
ENV TOKENIZERS_PARALLELISM=false

RUN apt-get update && apt-get install -y \
    --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv

COPY app ./app

RUN mkdir -p /app/qdrant_storage /app/model_cache

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]