import hashlib
import hmac
import os
from typing import Annotated, Optional, Self

from psycopg.rows import class_row
from pydantic import BaseModel, Field

from app.dependencies.db import DBDep


class BaseCredentials(BaseModel):
    username: Annotated[str, Field(min_length=3, max_length=64)]


class Credentials(BaseCredentials):
    password: Annotated[str, Field(min_length=3, max_length=256)]


iterations = 200000


class DBCredentials(BaseCredentials):
    salt: str
    pw_hash: str

    @staticmethod
    def hashpw(salt: bytes, password: str) -> bytes:
        return hashlib.pbkdf2_hmac(
            hash_name="sha256",
            iterations=iterations,
            salt=salt,
            password=password.encode(),
        )

    @classmethod
    async def create(cls, db: DBDep, creds: Credentials) -> Optional[Self]:
        salt = os.urandom(16)
        pw_hash = cls.hashpw(salt, creds.password)

        async with db.cursor(row_factory=class_row(cls)) as cur:
            await cur.execute(
                """
                INSERT INTO creds (username, pw_hash, salt)
                VALUES (%(username)s, %(pw_hash)s, %(salt)s)
                RETURNING *;
            """,
                {
                    "username": creds.username,
                    "pw_hash": pw_hash.hex(),
                    "salt": salt.hex(),
                },
            )
            new_creds = await cur.fetchone()

        return new_creds

    @classmethod
    async def get(cls, db: DBDep, creds: Credentials) -> Optional[Self]:
        async with db.cursor(row_factory=class_row(cls)) as cur:
            await cur.execute(
                """
                SELECT * FROM creds WHERE username = %(username)s;
                """,
                {
                    "username": creds.username,
                },
            )
            new_creds = await cur.fetchone()

        if new_creds is None:
            return None

        pw_hash = cls.hashpw(bytes.fromhex(new_creds.salt), creds.password)
        if not hmac.compare_digest(pw_hash, bytes.fromhex(new_creds.pw_hash)):
            return None

        return new_creds
