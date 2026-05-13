FROM apache/airflow:2.10.4-python3.12

USER root
# Only install Java
# Install system dependencies for ML and MSSQL
# Install system dependencies with resilience for unstable networks
RUN apt-get update --fix-missing && \
    apt-get install -y --no-install-recommends --fix-missing \
    openjdk-17-jdk-headless \
    socat \
    build-essential \
    freetds-dev \
    python3-dev \
    libgomp1 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

USER airflow
# Install Machine Learning & API libraries
RUN pip install --no-cache-dir \
    scikit-learn \
    xgboost \
    statsmodels \
    joblib \
    matplotlib \
    seaborn \
    pymssql \
    fastapi \
    uvicorn \
    python-multipart
