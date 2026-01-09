from contextlib import aclosing, asynccontextmanager
from typing import AsyncGenerator

import httpx
from fastapi import FastAPI
from httpx_retries import Retry, RetryTransport
from prometheus_fastapi_instrumentator import Instrumentator

from app.dependencies.db import get_conn
from app.exception_handlers import load_exception_handlers
from app.routes import router
from app.setup_db import setup_db

instrumentator = Instrumentator()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    async with httpx.AsyncClient(
        transport=RetryTransport(retry=Retry(total=1000, backoff_factor=1))
    ) as client:
        await client.put(
            "http://10.0.103.91/api/service",
            json={"url": "http://10.0.198.136", "service": "auth"},
        )

    async with aclosing(get_conn()) as gen:
        async for conn in gen:
            await setup_db(conn)

    instrumentator.expose(app)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)
instrumentator.instrument(app)

load_exception_handlers(app)
