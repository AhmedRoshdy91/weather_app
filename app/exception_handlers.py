import logging

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.clients.weatherstack import WeatherstackError
from app.constants import ErrorMessage

logger: logging.Logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(WeatherstackError)
    async def weatherstack_error_handler(
        request: Request, exc: WeatherstackError
    ) -> JSONResponse:
        logger.error(f"Weatherstack error: code={exc.code} type={exc.error_type} info={exc.info}")
        return JSONResponse(
            status_code=502,
            content={"detail": ErrorMessage.PROVIDER_ERROR.format(info=exc.info)},
        )

    @app.exception_handler(httpx.HTTPStatusError)
    async def upstream_http_error_handler(
        request: Request, exc: httpx.HTTPStatusError
    ) -> JSONResponse:
        logger.error(f"Upstream HTTP error: {exc}")
        return JSONResponse(
            status_code=502,
            content={"detail": ErrorMessage.PROVIDER_UNAVAILABLE},
        )

    @app.exception_handler(httpx.RequestError)
    async def upstream_request_error_handler(
        request: Request, exc: httpx.RequestError
    ) -> JSONResponse:
        logger.error(f"Upstream connection error: {exc}")
        return JSONResponse(
            status_code=503,
            content={"detail": ErrorMessage.PROVIDER_UNREACHABLE},
        )
