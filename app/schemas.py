from pydantic import BaseModel


class WeatherResponse(BaseModel):
    city: str
    country: str
    temperature_c: int
    feels_like_c: int
    humidity: int
    wind_speed_kmh: int
    wind_direction: str
    pressure_mb: int
    description: str
    observation_time: str


class ErrorResponse(BaseModel):
    detail: str
