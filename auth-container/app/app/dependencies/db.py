from contextlib import asynccontextmanager
from typing import Annotated, AsyncGenerator

from fastapi import Depends
from psycopg import AsyncConnection
from psycopg.rows import TupleRow


async def get_conn() -> AsyncGenerator[AsyncConnection[TupleRow]]:
    async with await AsyncConnection.connect(
        "postgres://postgres:changeme@db"
    ) as conn:
        yield conn


DBDep = Annotated[AsyncConnection[TupleRow], Depends(get_conn)]
