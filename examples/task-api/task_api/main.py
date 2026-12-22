from racerapi import create_app
from task_api.api import router

app = create_app(title="RacerAPI Task Demo", discover_builtin_modules=False)
app.include_router(router)
