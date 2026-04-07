from fastapi import APIRouter, Depends, Query

from app.dependencies import get_weather_service
from app.schemas import WeatherResponse
from app.services.weather import WeatherService

router: APIRouter = APIRouter()

CITY_MIN_LENGTH: int = 1
CITY_MAX_LENGTH: int = 100


@router.get(
    "/weather",
    response_model=WeatherResponse,
    summary="Get current weather for a city",
    responses={
        400: {"description": "Invalid or missing city parameter"},
        502: {"description": "Weatherstack API error"},
    },
)
async def get_weather(
    city: str = Query(
        ...,
        min_length=CITY_MIN_LENGTH,
        max_length=CITY_MAX_LENGTH,
        description="City name to get weather for",
        examples=["London", "New York", "Tokyo"],
    ),
    weather_service: WeatherService = Depends(get_weather_service),
) -> WeatherResponse:
    return await weather_service.get_weather(city)
