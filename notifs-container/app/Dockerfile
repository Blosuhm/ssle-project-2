FROM ghcr.io/astral-sh/uv:python3.14-trixie

# The installer requires curl (and certificates) to download the release archive
RUN apt-get update \
				&& apt-get install -y --no-install-recommends etcd-server etcd-client


WORKDIR /app

COPY pyproject.toml uv.lock /app

RUN uv sync --locked

COPY . /app

CMD ["./entrypoint.sh"]
