---
title: "Public contracts"
description: "Supported application, module, dependency and response contracts."
---

RacerAPI contracts describe the boundaries applications can rely on. The public API is intentionally smaller than the internal implementation.

## Application contract

Create an application through the package-level factory:

\`\`\`python
from racerapi import create_app

app = create_app(title="Inventory API")
\`\`\`

The factory returns a FastAPI ASGI application. It owns an application-scoped dependency container, loads configured plugins, registers built-in modules and installs framework error handling.

## Module contract

A feature module should keep these responsibilities separate:

| File | Responsibility |
| --- | --- |
| \`api.py\` | HTTP routing, request parsing and response mapping |
| \`schemas.py\` | Input and output validation |
| \`service.py\` | Business rules and use cases |
| \`repo.py\` | Persistence operations |
| \`deps.py\` | Dependency providers |
| \`models.py\` | Persistence models |
| \`tests/\` | Module-level behavior tests |

Routes depend on services. Services depend on repository abstractions. Services must not depend on FastAPI request or response objects.

## Configuration contract

| Setting | Environment aliases | Default |
| --- | --- | --- |
| \`app_env\` | \`APP_ENV\`, \`RACERAPI_ENV\` | \`dev\` |
| \`sql_database_url\` | \`SQL_DATABASE_URL\`, \`RACERAPI_DATABASE_URL\` | local SQLite |
| \`mongo_database_url\` | \`MONGO_DATABASE_URL\` | local MongoDB URL |
| \`log_level\` | \`LOG_LEVEL\`, \`RACERAPI_LOG_LEVEL\` | \`INFO\` |
| \`plugins\` | Settings field | empty list |

Use \`get_settings()\` for cached process configuration. Tests that need isolation should construct \`Settings(_env_file=None)\` and explicitly control environment variables.

## Success response

The response helper returns:

\`\`\`json
{
  "status": "success",
  "message": "ok",
  "data": {}
}
\`\`\`

Existing route return values are not automatically wrapped. Use the helper when an endpoint adopts the shared envelope.

## Error response

Expected domain failures, request validation failures and framework HTTP errors use this shape:

\`\`\`json
{
  "error": {
    "code": "not_found",
    "message": "Task 42 not found",
    "request_id": "req-123"
  }
}
\`\`\`

Validation failures can include a \`details\` array. The response also includes the \`x-request-id\` header. A supplied request ID is echoed when it is non-empty and no longer than 128 characters; otherwise the framework generates one.

| Exception | HTTP status | Code |
| --- | ---: | --- |
| \`NotFoundError\` | 404 | \`not_found\` |
| \`ConflictError\` | 409 | \`conflict\` |
| \`ValidationError\` | 422 | \`validation_error\` |
| \`DomainError\` | 400 | \`domain_error\` |
| Request validation | 422 | \`validation_error\` |
| FastAPI/Starlette HTTP exception | Original status | \`http_error\` |

Do not expose stack traces, SQL statements, credentials or internal exception objects in client responses.

## Plugin contract

A plugin exposes the following optional hooks:

\`\`\`python
class Plugin:
    def register(self, container) -> None:
        """Register dependency providers."""

    def register_app(self, app) -> None:
        """Register application integrations."""

    def register_cli(self, cli) -> None:
        """Register CLI commands."""
\`\`\`

The current loader logs plugin import and registration failures and continues application startup. A plugin listed in configuration is therefore not proof that it initialized successfully. Applications that require a plugin should verify its availability with a startup health check or an explicit integration test. Avoid relying on a silently skipped optional integration.

## Compatibility policy

The supported baseline is the package-level \`create_app\` factory, the \`racerapi\` CLI entry point, documented settings, module layout and contracts on this page. Internal modules are not stable extension points unless explicitly documented.
