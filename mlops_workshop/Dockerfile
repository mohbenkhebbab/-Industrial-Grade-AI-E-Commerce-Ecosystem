# Dockerfile - Multi-stage Docker image for MLOps

# ============= BASE STAGE =============
FROM python:3.10-slim as base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# ============= BUILDER STAGE =============
FROM base as builder

COPY requirements-docker.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --user -r requirements-docker.txt

# ============= PRODUCTION STAGE =============
FROM base as production

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Add user local bin to PATH
ENV PATH=/root/.local/bin:$PATH

# Copy application
COPY . /app/

# Create necessary directories
RUN mkdir -p /app/logs /app/models /app/data

# Expose ports
EXPOSE 8000 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command: start API
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]

# ============= DEVELOPMENT STAGE =============
FROM production as development

# Install dev dependencies
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    flake8 \
    black \
    isort \
    ipython \
    jupyter \
    jupyterlab

# Expose Jupyter
EXPOSE 8888

# Default command: shell
CMD ["/bin/bash"]
