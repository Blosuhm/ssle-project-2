import logging
from contextlib import aclosing, asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter

from app.dependencies.db import get_conn
from app.routes import router
from app.setup_db import setup_db

from .exception_handlers import load_exception_handlers

REQUESTS_BY_IP = Counter(
    "http_requests_by_client_ip_total",
    "Total HTTP requests by client IP",
    ['client_ip']
)


def ip_counter(info):
    # `info` is a wrapper that has request, response, etc.
    request: Request = info.request
    # get client IP; beware of proxies!
    client_ip = request.client.host
    REQUESTS_BY_IP.labels(client_ip=client_ip).inc()


instrumentator = Instrumentator()
instrumentator.add(ip_counter)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with aclosing(get_conn()) as gen:
        async for conn in gen:
            await setup_db(conn)

    instrumentator.expose(app)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)

instrumentator.instrument(app)

logging.basicConfig(level="INFO")

load_exception_handlers(app)
