from typing import Dict

import httpx
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder
from pydantic import AnyHttpUrl, JsonValue

from app.dependencies.etcd import EtcdDep

router = APIRouter(prefix="/notif", tags=["Notifications API"])

GenericJson = Dict[str, JsonValue]


@router.post("")
async def event(body: GenericJson, etcd_client: EtcdDep) -> None:
    result = etcd_client.get_prefix("/notifs/")
    async with httpx.AsyncClient() as client:
        for value, _ in result:
            url = AnyHttpUrl(bytes(value).decode())
            await client.post(str(url), json=jsonable_encoder(body))
