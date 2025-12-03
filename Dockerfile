FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy application files
COPY conflict_detector.py .
COPY conflict_analyzer.py .
COPY label_resolver.py .
COPY main.py .
COPY test_suite.py .
COPY requirements.txt .

# Copy dataset (if available)
COPY tickets_label.jsonl .

# Create output directory
RUN mkdir -p /app/output

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Default command: run the main processing pipeline
CMD ["python", "main.py"]

# To run tests instead, use:
# docker run <image> python test_suite.py
