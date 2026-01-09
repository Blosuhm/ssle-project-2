from typing import Annotated

from pydantic import AnyHttpUrl, BaseModel, Field


class RegisterRequest(BaseModel):
    service: Annotated[str, Field(min_length=1)]
    url: AnyHttpUrl
