import httpx

from app.config import Settings
from app.constants import (
    ErrorMessage,
    WeatherstackEndpoint,
    WeatherstackParam,
    WeatherstackUnit,
)
from app.types import WeatherData


class WeatherstackError(Exception):
    """Raised when the Weatherstack API returns an error."""

    def __init__(self, code: int, error_type: str, info: str) -> None:
        self.code = code
        self.error_type = error_type
        self.info = info
        super().__init__(info)


class WeatherstackClient:
    def __init__(self, http_client: httpx.AsyncClient, settings: Settings) -> None:
        self._http_client = http_client
        self._base_url = settings.weatherstack_base_url
        self._api_key = settings.weatherstack_api_key

    def _parse_response(self, data: dict) -> WeatherData:
        location: dict = data["location"]
        current: dict = data["current"]
        descriptions: list[str] = current.get("weather_descriptions", [])

        return WeatherData(
            city=location["name"],
            country=location["country"],
            temperature_c=current["temperature"],
            feels_like_c=current["feelslike"],
            humidity=current["humidity"],
            wind_speed_kmh=current["wind_speed"],
            wind_direction=current["wind_dir"],
            pressure_mb=current["pressure"],
            description=descriptions[0] if descriptions else ErrorMessage.NO_DESCRIPTION,
            observation_time=current["observation_time"],
        )

    async def get_current_weather(self, city: str) -> WeatherData:
        response = await self._http_client.get(
            f"{self._base_url}{WeatherstackEndpoint.CURRENT}",
            params={
                WeatherstackParam.ACCESS_KEY: self._api_key,
                WeatherstackParam.QUERY: city,
                WeatherstackParam.UNITS: WeatherstackUnit.METRIC,
            },
        )
        response.raise_for_status()
        data: dict = response.json()

        if "success" in data and data["success"] is False:
            error: dict = data.get("error", {})
            raise WeatherstackError(
                code=error.get("code", 0),
                error_type=error.get("type", ErrorMessage.UNKNOWN_TYPE),
                info=error.get("info", ErrorMessage.UNKNOWN_WEATHERSTACK),
            )

        return self._parse_response(data)
