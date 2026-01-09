from http import HTTPStatus
from typing import List, Optional, TypeVar

import httpx
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder

from app.dependencies.db import DBDep
from app.exceptions import ApiException
from app.models.quote import DBQuote, Quote

router = APIRouter(prefix="/quote", tags=["Quote API"])

T = TypeVar("T")


def optional_to_404(value: Optional[T]) -> T:
    if value is None:
        raise RuntimeError
    return value


@router.post("")
async def create_quote(db: DBDep, body: Quote) -> DBQuote:
    quote = optional_to_404(await DBQuote.create(db, body))

    async with httpx.AsyncClient() as client:
        res = await client.get("http://10.0.103.91/api/service/notifs")
        if not res.is_success:
            raise ApiException(HTTPStatus.INTERNAL_SERVER_ERROR)

        notifs_url: str = res.json()["url"].rstrip("/")
        await client.post(f"{notifs_url}/api/notif", json=jsonable_encoder(quote))
    return quote


@router.get("")
async def list_quotes(db: DBDep) -> List[DBQuote]:
    return await DBQuote.all(db)


@router.get("/{id}")
async def get_quote(db: DBDep, id: int) -> DBQuote:
    return optional_to_404(await DBQuote.one(db, id))


@router.put("/{id}")
async def update_quote(db: DBDep, id: int, body: Quote):
    return optional_to_404(await DBQuote.update(db, id, body))


@router.delete("/{id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_quote(db: DBDep, id: int) -> None:
    await DBQuote.delete(db, id)
