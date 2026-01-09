from http import HTTPStatus
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, Header

from app.exceptions import ApiException
from app.routes.quote import router as quote_router


async def auth(authorization: Annotated[str, Header()]):
    auth_token = authorization[len("Bearer ") :]
    httpx_client = httpx.AsyncClient()
    res = await httpx_client.get("http://10.0.103.91/api/service/auth")
    if not res.is_success:
        raise ApiException(HTTPStatus.INTERNAL_SERVER_ERROR)

    auth_url: str = res.json()["url"].rstrip("/")
    res = await httpx_client.get(
        f"{auth_url}/api/auth/validate", params={"token": auth_token}
    )

    if not res.is_success:
        raise ApiException(HTTPStatus.UNAUTHORIZED)


router = APIRouter(prefix="/api", dependencies=[Depends(auth)])
router.include_router(quote_router)
