import logging

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project, Task, User
from app.modules.projects.service import get_owned_project
from app.worker.tasks import notify_task_created

log = logging.getLogger(__name__)


def create_task(db: Session, user: User, project_id: int, title: str) -> Task:
    project = get_owned_project(db, user, project_id)
    task = Task(title=title, project_id=project.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    # Фоновая задача Celery: уведомление о создании записи
    try:
        notify_task_created.delay(task.id, task.title, project.owner.email)
    except Exception:  # брокер недоступен — API не должен падать
        log.exception("Failed to enqueue notification for task %s", task.id)
    return task


def list_tasks(db: Session, user: User, project_id: int) -> list[Task]:
    project = get_owned_project(db, user, project_id)
    return list(db.scalars(select(Task).where(Task.project_id == project.id).order_by(Task.id)))


def update_task(db: Session, user: User, task_id: int, changes: dict) -> Task:
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
    get_owned_project(db, user, task.project_id)  # проверка прав
    for key, value in changes.items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task
