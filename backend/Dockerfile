FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

# Venv fora de /app: o bind mount do código não pode esconder as dependências.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    HF_HOME=/root/.cache/huggingface \
    PYTHONUNBUFFERED=1

WORKDIR /app

# make roda no build e nos comandos dos serviços (run, preprocess, artifacts).
RUN apt-get update \
    && apt-get install -y --no-install-recommends make \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock Makefile ./
RUN make install nlp-setup
