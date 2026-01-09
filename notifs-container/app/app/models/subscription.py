from pydantic import AnyHttpUrl, BaseModel


class Subscription(BaseModel):
    webhook_url: AnyHttpUrl
