---
title: "Error handling"
description: "Domain exceptions, validation failures and request correlation."
---

Raise a framework domain exception for expected business failures:

\`\`\`python
from racerapi.core.exceptions import ConflictError, NotFoundError

raise NotFoundError("Task not found")
raise ConflictError("A task with this title already exists")
\`\`\`

The application bootstrap maps domain exceptions to safe JSON error envelopes. Request validation errors use the same envelope and may include structured field details. Every response receives an \`x-request-id\` header; a valid caller-provided ID is preserved, otherwise a new ID is generated.

Do not use exceptions for ordinary control flow. Do not return database exceptions, stack traces or secrets to clients. Log unexpected exceptions server-side with the request ID and return a generic server error through the standard ASGI error handling path.
