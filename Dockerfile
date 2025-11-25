FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml .
COPY uv.lock .
RUN uv sync --all-groups --frozen
COPY .env.example .env
COPY . .
EXPOSE 8080
