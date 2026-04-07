import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.cache.pool import redis_connection_pool
from app.cache.repository import RedisCacheRepository
from app.clients.weatherstack import WeatherstackClient
from app.config import Settings
from app.constants import AppInfo, LogConfig
from app.exception_handlers import register_exception_handlers
from app.routes.weather import router as weather_router
from app.services.weather import WeatherService

log_formatter: logging.Formatter = logging.Formatter(
    fmt=LogConfig.FORMAT,
    style=LogConfig.STYLE,
)

console_handler: logging.StreamHandler = logging.StreamHandler()
console_handler.setFormatter(log_formatter)

file_handler: logging.FileHandler = logging.FileHandler(LogConfig.FILE_PATH)
file_handler.setFormatter(log_formatter)

root_logger: logging.Logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
root_logger.addHandler(console_handler)
root_logger.addHandler(file_handler)

logger: logging.Logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = Settings()

    async with (
        redis_connection_pool(settings) as redis_client,
        httpx.AsyncClient(timeout=settings.http_client_timeout) as http_client,
    ):
        cache_repo: RedisCacheRepository = RedisCacheRepository(redis_client)
        weatherstack_client: WeatherstackClient = WeatherstackClient(http_client, settings)
        app.state.weather_service = WeatherService(
            cache=cache_repo,
            client=weatherstack_client,
            cache_ttl=settings.cache_ttl_seconds,
        )

        logger.info("Application started")
        yield
        logger.info("Application shutting down")


app: FastAPI = FastAPI(
    title=AppInfo.TITLE,
    description=AppInfo.DESCRIPTION,
    version=AppInfo.VERSION,
    lifespan=lifespan,
)

app.include_router(weather_router)
register_exception_handlers(app)
