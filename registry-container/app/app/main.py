import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.exception_handlers import load_exception_handlers
from app.routers import router

instrumentator = Instrumentator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    instrumentator.expose(app)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)

load_exception_handlers(app)

logging.basicConfig(level="INFO")


instrumentator.instrument(app)
