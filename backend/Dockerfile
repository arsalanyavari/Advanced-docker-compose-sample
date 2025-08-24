ARG PYTHON_VERSION=3.12.5

FROM python:${PYTHON_VERSION}-slim AS builder
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip \
    && pip install --prefix=/opt/venv -r requirements.txt

FROM python:${PYTHON_VERSION}-slim AS develop
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=builder /opt/venv /usr/local
COPY . .
ENV GUNICORN_CMD_ARGS="--workers=2 --threads=2 --timeout=30 --graceful-timeout=30"
EXPOSE 5000
CMD ["gunicorn", "--reload", "--bind", "0.0.0.0:5000", "app:app"]

FROM gcr.io/distroless/python3-debian12 AS production
WORKDIR /app
COPY --from=builder /opt/venv /usr/local
COPY app.py ./
ENV PYTHONPATH="/usr/local/lib/python3.12/site-packages" PATH="/usr/local/bin:${PATH}" \
    GUNICORN_CMD_ARGS="--workers=2 --threads=2 --timeout=30 --graceful-timeout=30"
USER nonroot
EXPOSE 5000
ENTRYPOINT ["python3", "-m", "gunicorn", "--bind", "0.0.0.0:5000", "app:app"]

