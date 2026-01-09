from pydantic import BaseModel


class EtcdSettings(BaseModel):
    host: str = "127.0.0.1"
    port: int = 2379
