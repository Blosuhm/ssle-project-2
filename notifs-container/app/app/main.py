import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from httpx_retries import Retry, RetryTransport
from prometheus_fastapi_instrumentator import Instrumentator

from app.exception_handlers import load_exception_handlers
from app.routers import router

instrumentator = Instrumentator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(
        transport=RetryTransport(retry=Retry(total=1000, backoff_factor=1))
    ) as client:
        await client.put(
            "http://10.0.103.91/api/service",
            json={"url": "http://10.0.176.139", "service": "notifs"},
        )
    instrumentator.expose(app)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)

load_exception_handlers(app)

logging.basicConfig(level="INFO")


instrumentator.instrument(app)
