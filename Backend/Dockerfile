# Dockerfile for backend (expects model files to be mounted to /models)
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# install system deps for llama-cpp-python and sentence-transformers
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git curl ca-certificates libglib2.0-0 libsndfile1 libssl-dev \
    libopenblas-dev wget && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy app
COPY ./app ./app

# create uploads folder
RUN mkdir -p /uploads /models

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
