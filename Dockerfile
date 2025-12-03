# Use official Python runtime as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY conflict_detector.py .
COPY process_dataset.py .
COPY test_conflict_detector.py .
COPY tickets_label.jsonl .

# Create output directory
RUN mkdir -p /app/results

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Default command: run the processing script
CMD ["python", "process_dataset.py", "--input", "tickets_label.jsonl", "--output", "results/"]
