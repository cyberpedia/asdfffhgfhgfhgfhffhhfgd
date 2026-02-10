from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.core.config import settings
from app.core.logging import configure_logging
from app.interfaces.http.api_v1.routes import router as api_router
from app.interfaces.http.mcq import router as mcq_router
from app.interfaces.http.middleware import RequestSigningMiddleware, SecurityHeadersMiddleware


limiter = Limiter(key_func=get_remote_address)


def app_factory() -> FastAPI:
    configure_logging()
    app = FastAPI(title=settings.app_name, version="1.0.0", openapi_version="3.1.0")

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_handler)
    app.add_exception_handler(RequestValidationError, _validation_exception_handler)

    app.add_middleware(SlowAPIMiddleware)
    app.add_middleware(RequestSigningMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "X-Cerberus-Sig"],
    )

    app.include_router(api_router)
    app.include_router(mcq_router)

    @app.middleware("http")
    async def attach_request_id(request: Request, call_next):  # type: ignore[no-untyped-def]
        request.state.request_id = str(uuid4())
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    return app


async def _rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        content={"error": "RATE_LIMITED", "detail": str(exc), "request_id": str(request.state.request_id)},
    )


async def _validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"error": "VALIDATION_ERROR", "detail": str(exc), "request_id": str(request.state.request_id)},
    )


app = app_factory()
