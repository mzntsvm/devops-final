from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user
from app.models import User
from app.modules.tasks import service
from app.modules.tasks.schemas import TaskCreate, TaskOut, TaskUpdate

router = APIRouter(tags=["tasks"])


@router.post("/projects/{project_id}/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create(project_id: int, data: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.create_task(db, user, project_id, data.title)


@router.get("/projects/{project_id}/tasks", response_model=list[TaskOut])
def list_(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.list_tasks(db, user, project_id)


@router.patch("/tasks/{task_id}", response_model=TaskOut)
def update(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.update_task(db, user, task_id, data.model_dump(exclude_unset=True))
