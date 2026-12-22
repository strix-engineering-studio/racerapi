from racerapi.core.exceptions import NotFoundError

from .repository import Task, TaskRepository


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def list_tasks(self) -> list[Task]:
        return self._repository.list()

    def create_task(self, title: str) -> Task:
        return self._repository.create(title)

    def get_task(self, task_id: int) -> Task:
        task = self._repository.get(task_id)
        if task is None:
            raise NotFoundError(f"Task {task_id} not found")
        return task

    def delete_task(self, task_id: int) -> None:
        if not self._repository.delete(task_id):
            raise NotFoundError(f"Task {task_id} not found")
