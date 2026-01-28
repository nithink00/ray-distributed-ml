from pydantic import BaseModel


class Settings(BaseModel):
    ray_address: str | None = None
    batch_size: int = 100
    num_workers: int = 4
    model_replicas: int = 2
    api_host: str = "0.0.0.0"
    api_port: int = 8000


settings = Settings()
