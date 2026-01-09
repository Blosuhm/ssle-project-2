from http import HTTPStatus
from typing import Optional


class ApiException(Exception):
    def __init__(self, status_code: HTTPStatus, details: Optional[str] = None) -> None:
        self.status_code = status_code
        self.details = details
