from typing import Annotated, List, Optional, Self

from psycopg.rows import class_row
from pydantic import BaseModel, Field

from app.dependencies.db import DBDep


class Quote(BaseModel):
    content: Annotated[str, Field(min_length=1)]
    author: Annotated[str, Field(min_length=1)]
    year: int


type QuoteId = int


class DBQuote(Quote):
    id: QuoteId

    @classmethod
    async def create(cls, db: DBDep, quote: Quote) -> Optional[Self]:
        async with db.cursor(row_factory=class_row(cls)) as cur:
            await cur.execute(
                """
            INSERT INTO quotes (content, author, year)
            VALUES (%(content)s, %(author)s, %(year)s)
            RETURNING *;
            """,
                quote.model_dump(),
            )
            new_quote = await cur.fetchone()
        return new_quote

    @classmethod
    async def all(cls, db: DBDep) -> List[Self]:
        async with db.cursor(row_factory=class_row(cls)) as cur:
            await cur.execute(
                """
            SELECT * FROM quotes;
            """
            )
            quotes = await cur.fetchall()
        return quotes

    @classmethod
    async def one(cls, db: DBDep, id: QuoteId) -> Optional[Self]:
        async with db.cursor(row_factory=class_row(cls)) as cur:
            await cur.execute(
                """
            SELECT * FROM quotes WHERE id = %s;
            """,
                (id,),
            )
            quote = await cur.fetchone()
        return quote

    @classmethod
    async def delete(cls, db: DBDep, id: QuoteId) -> Optional[Self]:
        async with db.cursor(row_factory=class_row(cls)) as cur:
            await cur.execute(
                """
            DELETE FROM quotes WHERE id = %s RETURNING *;
            """,
                (id,),
            )
            quote = await cur.fetchone()
        return quote

    @classmethod
    async def update(cls, db: DBDep, id: QuoteId, quote: Quote) -> Optional[Self]:
        async with db.cursor(row_factory=class_row(cls)) as cur:
            quote_d = quote.model_dump()
            quote_d["id"] = id
            await cur.execute(
                """
            UPDATE quotes SET content = %(content)s, author = %(author)s, year = %(year)s WHERE id = %(id)s RETURNING *;
            """,
                quote_d,
            )
            updated_quote = await cur.fetchone()
        return updated_quote
