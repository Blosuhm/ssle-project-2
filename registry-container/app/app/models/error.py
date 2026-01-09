from http import HTTPStatus
from typing import Optional

from pydantic import BaseModel


class ErrorInfo(BaseModel):
    status_code: HTTPStatus = HTTPStatus.INTERNAL_SERVER_ERROR
    details: Optional[str] = None
