import base64
from typing import Optional

from pydantic import BaseModel


class Payload(BaseModel):
    username: str


def get_username_from_token_authz_header(authz: str) -> Optional[str]:
    print(authz)
    token = authz[len("Bearer ") :].split(".")
    if len(token) != 3:
        return None

    payload_b64 = token[1] + "=="
    print(payload_b64)
    payload_bytes = base64.b64decode(payload_b64)
    print(payload_bytes)
    try:
        payload = Payload.model_validate_json(payload_bytes)
    except:
        return None

    return payload.username
