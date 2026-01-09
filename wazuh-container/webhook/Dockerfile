FROM ghcr.io/astral-sh/uv:python3.14-trixie

WORKDIR /app

COPY pyproject.toml uv.lock /app

RUN uv sync --locked

COPY . /app

EXPOSE 6969

CMD ["./entrypoint.sh"]

