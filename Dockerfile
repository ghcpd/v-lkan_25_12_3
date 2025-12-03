FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY conflict_resolver conflict_resolver
COPY tickets_label.jsonl tickets_label.jsonl
COPY tests tests
ENTRYPOINT ["python", "-m", "conflict_resolver.cli"]
