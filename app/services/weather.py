import logging

from app.cache.repository import CacheRepository
from app.clients.weatherstack import WeatherstackClient
from app.constants import CacheKey
from app.schemas import WeatherResponse
from app.types import WeatherData

logger = logging.getLogger(__name__)


class WeatherService:
    def __init__(
        self,
        cache: CacheRepository,
        client: WeatherstackClient,
        cache_ttl: int,
    ) -> None:
        self._cache = cache
        self._client = client
        self._cache_ttl = cache_ttl

    def _cache_key(self, city: str) -> str:
        return f"{CacheKey.WEATHER_PREFIX}:{city.lower().strip()}"

    async def get_weather(self, city: str) -> WeatherResponse:
        key: str = self._cache_key(city)

        cached: str | None = await self._cache.get(key)
        if cached is not None:
            logger.info(f"Cache hit for city={city}")
            return WeatherResponse.model_validate_json(cached)

        logger.info(f"Cache miss for city={city}, fetching from Weatherstack")
        weather_data: WeatherData = await self._client.get_current_weather(city)
        weather: WeatherResponse = WeatherResponse(**weather_data)

        await self._cache.set(key, weather.model_dump_json(), self._cache_ttl)

        return weather
