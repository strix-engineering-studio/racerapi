from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from racerapi import __version__
from racerapi.core.config.settings import get_settings
from racerapi.core.di import Container
from racerapi.core.exceptions import DomainError
from racerapi.core.logger import (
    configure_logging,
    get_logger,
    reset_request_id,
    set_request_id,
)
from racerapi.core.plugins.loader import load_plugins, register_app_plugins
from racerapi.modules import registry as modules_registry
from racerapi.shared.responses import error_response

logger = get_logger(__name__)


def _request_id(request: Request) -> str:
    return getattr(request.state, "request_id", None) or uuid4().hex


def create_app(
    title: str = "RacerAPI",
    version: str = __version__,
    *,
    discover_builtin_modules: bool = True,
) -> FastAPI:
    """Create a FastAPI app with an isolated DI container and configured modules."""
    settings = get_settings()
    configure_logging(settings.log_level)

    container = Container()
    container.register(type(settings), settings, scope="singleton")
    container.register("settings", settings, scope="singleton")
    container.register(Container, container, scope="singleton")

    plugins = load_plugins(settings, container=container)
    app = FastAPI(title=title, version=version)
    app.state.container = container

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        supplied_id = request.headers.get("x-request-id") or request.headers.get(
            "x-correlation-id"
        )
        request_id = supplied_id.strip() if supplied_id else ""
        if not request_id or len(request_id) > 128:
            request_id = uuid4().hex

        request.state.request_id = request_id
        token = set_request_id(request_id)
        try:
            response = await call_next(request)
        finally:
            reset_request_id(token)

        response.headers["x-request-id"] = request_id
        return response

    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError):
        request_id = _request_id(request)
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(exc.code, str(exc), request_id),
            headers={"x-request-id": request_id},
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_handler(request: Request, exc: RequestValidationError):
        request_id = _request_id(request)
        details = [
            {
                "location": ".".join(str(part) for part in item.get("loc", ())),
                "message": item.get("msg", "Invalid value"),
                "type": item.get("type", "value_error"),
            }
            for item in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=error_response(
                "validation_error",
                "Request validation failed",
                request_id,
                details,
            ),
            headers={"x-request-id": request_id},
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        request_id = _request_id(request)
        message = exc.detail if isinstance(exc.detail, str) else "HTTP request failed"
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response("http_error", message, request_id),
            headers={"x-request-id": request_id},
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(request: Request, exc: Exception):
        request_id = _request_id(request)
        token = set_request_id(request_id)
        try:
            logger.exception("Unhandled application exception")
        finally:
            reset_request_id(token)
        return JSONResponse(
            status_code=500,
            content=error_response(
                "internal_server_error",
                "An unexpected error occurred",
                request_id,
            ),
            headers={"x-request-id": request_id},
        )

    register_app_plugins(app, plugins)

    if discover_builtin_modules:
        import racerapi.modules as modules_pkg

        for _, name, ispkg in pkgutil.iter_modules(modules_pkg.__path__):
            if not ispkg or name.startswith("_"):
                continue

            package_dir = Path(modules_pkg.__file__).parent / name
            module_entry = package_dir / "module.py"
            api_entry = package_dir / "api.py"

            if module_entry.is_file():
                module = importlib.import_module(f"racerapi.modules.{name}.module")
                register = getattr(module, "register", None)
                if callable(register):
                    register(container, app)
            elif api_entry.is_file():
                importlib.import_module(f"racerapi.modules.{name}.api")

    for router in modules_registry.get_routers():
        app.include_router(router)

    @app.get("/", tags=["system"], include_in_schema=False)
    def root() -> dict[str, str]:
        return {"status": "ok", "environment": settings.app_env}

    return app


__all__ = ["create_app"]
