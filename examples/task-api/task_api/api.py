from fastapi import APIRouter, status

from .repository import TaskRepository
from .schemas import TaskCreate, TaskRead
from .service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])
_repository = TaskRepository()
_service = TaskService(_repository)


@router.get("", response_model=list[TaskRead])
def list_tasks() -> list[TaskRead]:
    return [TaskRead.model_validate(task) for task in _service.list_tasks()]


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> TaskRead:
    return TaskRead.model_validate(_service.create_task(payload.title))


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int) -> TaskRead:
    return TaskRead.model_validate(_service.get_task(task_id))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    _service.delete_task(task_id)
