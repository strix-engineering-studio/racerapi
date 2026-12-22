from dataclasses import dataclass


@dataclass
class Task:
    id: int
    title: str
    completed: bool = False


class TaskRepository:
    """In-memory persistence adapter used by the runnable demo."""

    def __init__(self) -> None:
        self._items: dict[int, Task] = {}
        self._next_id = 1

    def list(self) -> list[Task]:
        return list(self._items.values())

    def get(self, task_id: int) -> Task | None:
        return self._items.get(task_id)

    def create(self, title: str) -> Task:
        task = Task(id=self._next_id, title=title)
        self._items[task.id] = task
        self._next_id += 1
        return task

    def delete(self, task_id: int) -> bool:
        return self._items.pop(task_id, None) is not None
