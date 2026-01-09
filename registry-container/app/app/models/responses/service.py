from pydantic import AnyHttpUrl, BaseModel


class ServiceResponse(BaseModel):
    service: str
    url: AnyHttpUrl
