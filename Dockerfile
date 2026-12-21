FROM python:3.12-slim
WORKDIR /app
COPY incident_summarizer.py .
ENTRYPOINT ["python"]
