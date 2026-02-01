FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir -U pip && pip install --no-cache-dir ".[dev]"

COPY src /app/src

ENV PYTHONPATH=/app/src
EXPOSE 8000 8001

CMD ["python", "-m", "gcs_core.app"]
