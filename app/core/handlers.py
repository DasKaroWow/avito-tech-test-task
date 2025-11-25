from fastapi import HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.exception import AppError, Error, ErrorCode, ErrorResponse


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:  # pyright: ignore[reportUnusedParameter] # noqa: ARG001
    return JSONResponse(status_code=exc.status_code, content=exc.error.model_dump())


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:  # pyright: ignore[reportUnusedParameter] # noqa: ARG001
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=ErrorResponse(
            error=Error(
                code=ErrorCode.VALIDATION_ERROR,
                message=str(exc.errors()),
            ),
        ).model_dump(),
    )


async def http_error_handler(request: Request, exc: HTTPException) -> JSONResponse:  # pyright: ignore[reportUnusedParameter] # noqa: ARG001
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=Error(code=ErrorCode.GENERIC_ERROR, message=exc.detail),
        ).model_dump(),
    )
