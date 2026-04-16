FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml README.md todoc.py ./
COPY src ./src

ENV PYTHONPATH=/app/src

ENTRYPOINT ["python", "todoc.py"]
CMD ["list"]