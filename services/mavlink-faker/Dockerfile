FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir -U pip && pip install --no-cache-dir .

COPY src /app/src
ENV PYTHONPATH=/app/src

CMD ["python", "-m", "mavlink_faker.main"]
