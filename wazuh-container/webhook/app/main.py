import logging
import time
from typing import List, Optional

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field

app = FastAPI()

WAZUH_API_BASE = "https://localhost:55000"
WAZUH_API_USER = "wazuh"
WAZUH_API_PASS = "1hHU98S4FNij.FsNtc7FdXRY.aR8UyLz"
AR_COMMAND = "firewall-drop"
AR_TIMEOUT = 300

CLIENT_TIMEOUT = httpx.Timeout(10.0, connect=5.0)
VERIFY_SSL = False

logging.basicConfig(level="INFO")


class TokenManager:
    def __init__(self):
        self._token: str = ""
        self._expiry: float = float("-inf")

    async def get_token(self) -> str:
        now = time.time()

        if now + 5 >= self._expiry:
            await self._refresh_token()
        return self._token

    async def _refresh_token(self):
        url = f"{WAZUH_API_BASE}/security/user/authenticate?raw=true"
        auth = (WAZUH_API_USER, WAZUH_API_PASS)
        async with httpx.AsyncClient(
            timeout=CLIENT_TIMEOUT, verify=VERIFY_SSL
        ) as client:
            resp = await client.get(url, auth=auth)
        if resp.status_code != 200:
            raise HTTPException(
                status_code=500, detail=f"Auth failed: {resp.status_code} {resp.text}"
            )
        token = resp.content.decode()
        if not token:
            raise HTTPException(status_code=500, detail="No token in auth response")

        timeout = 900
        self._expiry = time.time() + timeout
        self._token = token


token_manager = TokenManager()


class AlertLabels(BaseModel):
    client_ip: Optional[str] = Field(None, alias="client_ip")


class Alert(BaseModel):
    status: str
    labels: AlertLabels
    annotations: dict
    startsAt: str
    endsAt: str


class AlertmanagerPayload(BaseModel):
    version: str
    groupKey: str
    receiver: str
    status: str
    alerts: List[Alert]


class ActiveResponseRequest(BaseModel):
    command: str
    arguments: Optional[list] = None
    alert: dict


@app.post("/alert")
async def alertmanager_webhook(
    payload: AlertmanagerPayload, background: BackgroundTasks
):

    ips_to_block = set()
    for alert in payload.alerts:
        ip = alert.labels.client_ip
        if ip:
            ips_to_block.add(ip)

    if not ips_to_block:

        raise HTTPException(status_code=400, detail="No client_ip in alerts")

    background.add_task(block_ips, list(ips_to_block))
    return {"status": "ok", "blocked": list(ips_to_block)}


async def block_ips(ips: List[str]):
    token = await token_manager.get_token()
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient(timeout=CLIENT_TIMEOUT, verify=VERIFY_SSL) as client:
        for ip in ips:
            body = ActiveResponseRequest(
                command=f"{AR_COMMAND}{AR_TIMEOUT}",
                alert={"data": {"srcip": ip}},
            )

            url = f"{WAZUH_API_BASE}/active-response?agents_list=007"
            logging.info(jsonable_encoder(body, exclude_unset=True))
            resp = await client.put(
                url, json=jsonable_encoder(body, exclude_unset=True), headers=headers
            )
            if resp.status_code not in (200, 202):
                print(f"Failed AR for {ip}: {resp.status_code} {resp.text}")
            else:
                print(f"Triggered AR for {ip}")
