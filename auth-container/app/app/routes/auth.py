from datetime import datetime, timedelta, timezone
from http import HTTPStatus

import jwt
from fastapi import APIRouter
from pydantic import BaseModel

from app.dependencies.db import DBDep
from app.exceptions import ApiException
from app.models.auth import Credentials, DBCredentials
from app.setup_db import setup_db

router = APIRouter(prefix="/auth")

iterations = 200000

key = b"changeme"


class Token(BaseModel):
    token: str


@router.post("/login")
async def login(db: DBDep, body: Credentials) -> Token:
    await setup_db(db)
    creds = await DBCredentials.get(db, body)
    if creds is None:
        raise ApiException(
            status_code=HTTPStatus.UNAUTHORIZED,
            details="Username or password is incorrect.",
        )

    token = jwt.encode(
        payload={
            "username": creds.username,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
        },
        key=key,
        algorithm="HS256",
    )
    return Token(token=token)


@router.post("/signup", status_code=HTTPStatus.NO_CONTENT)
async def signup(db: DBDep, body: Credentials) -> None:
    if (await DBCredentials.create(db, body)) is None:
        raise ApiException(
            status_code=HTTPStatus.FORBIDDEN, details="Username is already taken"
        )


@router.get("/validate", status_code=HTTPStatus.NO_CONTENT)
async def validate(token: str):
    try:
        jwt.decode(jwt=token, key=key, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise ApiException(status_code=HTTPStatus.UNAUTHORIZED)
