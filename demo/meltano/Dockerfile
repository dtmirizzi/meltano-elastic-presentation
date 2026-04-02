FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Meltano
RUN pip install --no-cache-dir meltano

# Install DuckDB and other Python deps
RUN pip install --no-cache-dir \
    duckdb \
    sentence-transformers \
    pandas \
    requests

WORKDIR /project

# Default command
CMD ["meltano", "--version"]
