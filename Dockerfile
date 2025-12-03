# syntax=docker/dockerfile:1
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml ./pyproject.toml
COPY README.md ./README.md
COPY src ./src

RUN pip install --no-cache-dir .

ENTRYPOINT ["python", "-m", "conflict_detector.cli"]
# Simple Dockerfile for conflict detector
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml ./
COPY src ./src
COPY tickets_label.jsonl ./
COPY README.md ./

# Optional: run tests during build
# RUN pytest -q

ENTRYPOINT ["python", "-m", "conflict_detector.cli"]
