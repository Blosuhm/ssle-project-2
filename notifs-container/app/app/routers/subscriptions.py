import logging
from http import HTTPStatus
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, Header

from app.dependencies.etcd import EtcdDep
from app.exceptions import ApiException
from app.models.subscription import Subscription
from app.utils.jwt_parisng import get_username_from_token_authz_header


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


router = APIRouter(
    prefix="/subscriptions", tags=["Notifications API"], dependencies=[Depends(auth)]
)


@router.put("", status_code=HTTPStatus.NO_CONTENT)
def subscribe(
    body: Subscription, etcd_client: EtcdDep, authorization: Annotated[str, Header()]
) -> None:
    logging.debug("Request Body: %s", body)
    username = get_username_from_token_authz_header(authorization)
    if username is None:
        return
    etcd_client.put(f"/notifs/{username}", str(body.webhook_url))


@router.delete("", status_code=HTTPStatus.NO_CONTENT)
def unsubscribe(etcd_client: EtcdDep, authorization: Annotated[str, Header()]) -> None:
    username = get_username_from_token_authz_header(authorization)
    if username is None:
        return
    etcd_client.delete(f"/notifs/{username}")
