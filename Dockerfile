FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

COPY pyproject.toml README.md todoc.py ./
COPY src ./src
COPY tests ./tests

RUN python -m unittest discover -s tests

VOLUME ["/app/data"]

ENTRYPOINT ["python", "todoc.py"]
CMD ["--file", "/app/data/db.sqlite3", "list"]