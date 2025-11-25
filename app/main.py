from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi

from app.api.pull_requests import router as pr_router
from app.api.stats import router as stats_router
from app.api.teams import router as teams_router
from app.api.users import router as users_router
from app.core.handlers import app_error_handler, http_error_handler, validation_exception_handler
from app.schemas.exception import AppError

app = FastAPI()

app.include_router(teams_router)
app.include_router(users_router)
app.include_router(pr_router)
app.include_router(stats_router)

app.add_exception_handler(AppError, app_error_handler)  # pyright: ignore[reportArgumentType]
app.add_exception_handler(RequestValidationError, validation_exception_handler)  # pyright: ignore[reportArgumentType]
app.add_exception_handler(HTTPException, http_error_handler)  # pyright: ignore[reportArgumentType]


def custom_openapi() -> dict[str, Any]:
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="PR Reviewer Assignment Service",
        version="1.0.0",
        routes=app.routes,
    )

    openapi_schema["components"]["schemas"].pop("HTTPValidationError", None)
    openapi_schema["components"]["schemas"].pop("ValidationError", None)

    for methods in openapi_schema["paths"].values():
        for info in methods.values():
            if "422" in info.get("responses", {}):
                del info["responses"]["422"]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
