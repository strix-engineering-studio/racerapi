# RacerAPI Task API demo

A small runnable example of a feature module with an API router, Pydantic schemas, service and repository.

Run from the repository root after installing RacerAPI:

\`\`\`bash
uvicorn task_api.main:app --app-dir examples/task-api --reload
\`\`\`

The demo uses an in-memory repository and is intentionally not a production persistence example.
