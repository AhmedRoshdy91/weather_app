from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    weatherstack_api_key: str
    weatherstack_base_url: str

    redis_host: str
    redis_port: int
    redis_db: int
    redis_username: str
    redis_password: str
    redis_max_connections: int

    cache_ttl_seconds: int
    http_client_timeout: int

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_username}:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
