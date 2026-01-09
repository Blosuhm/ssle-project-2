import logging
from http import HTTPStatus

from fastapi import FastAPI, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.exceptions import ApiException
from app.models.error import ErrorInfo


def load_exception_handlers(app: FastAPI):
    @app.exception_handler(RequestValidationError)
    def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> Response:
        logging.debug("%s", exc)
        body = ErrorInfo(status_code=HTTPStatus.UNPROCESSABLE_ENTITY)
        return JSONResponse(
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            content=jsonable_encoder(body, exclude_unset=True),
        )

    @app.exception_handler(ApiException)
    def api_error_handler(request: Request, exc: ApiException) -> Response:
        logging.debug("%s", exc)
        body = ErrorInfo(status_code=exc.status_code, details=exc.details)
        return JSONResponse(
            status_code=exc.status_code,
            content=jsonable_encoder(body, exclude_none=True),
        )
