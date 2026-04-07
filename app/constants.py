from enum import StrEnum


class AppInfo(StrEnum):
    TITLE = "Weather API"
    DESCRIPTION = "Production-ready weather API powered by Weatherstack"
    VERSION = "1.0.0"


class CacheKey(StrEnum):
    WEATHER_PREFIX = "weather"


class WeatherstackEndpoint(StrEnum):
    CURRENT = "/current"


class WeatherstackParam(StrEnum):
    ACCESS_KEY = "access_key"
    QUERY = "query"
    UNITS = "units"


class WeatherstackUnit(StrEnum):
    METRIC = "m"
    SCIENTIFIC = "s"
    FAHRENHEIT = "f"


class ErrorMessage(StrEnum):
    UNKNOWN_WEATHERSTACK = "Unknown Weatherstack error"
    UNKNOWN_TYPE = "unknown"
    PROVIDER_ERROR = "Weather provider error: {info}"
    PROVIDER_UNAVAILABLE = "Weather provider is currently unavailable"
    PROVIDER_UNREACHABLE = "Unable to reach weather provider"
    NO_DESCRIPTION = "N/A"


class LogConfig(StrEnum):
    FORMAT = "{asctime} [{levelname}] {name}: {message}"
    STYLE = "{"
    FILE_PATH = "logs/app.log"
