---
title: "Task API demo"
description: "A runnable example that demonstrates RacerAPI's module boundaries."
---

The repository includes a minimal Task API under \`examples/task-api\`. It demonstrates the framework factory, a route module, Pydantic schemas, a service, an in-memory repository, domain exceptions and API tests.

## Run it

From the repository root:

\`\`\`bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pip install -e .
uvicorn task_api.main:app --app-dir examples/task-api --reload
\`\`\`

Open \`http://127.0.0.1:8000/docs\`.

## Try the API

\`\`\`bash
curl -X POST http://127.0.0.1:8000/tasks \\
  -H 'content-type: application/json' \\
  -d '{"title":"Review RacerAPI contracts"}'

curl http://127.0.0.1:8000/tasks
curl http://127.0.0.1:8000/tasks/1
\`\`\`

The demo store is in memory and resets when the process restarts. It is for framework learning and contract verification, not production persistence.
