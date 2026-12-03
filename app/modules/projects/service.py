from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project, User


def create_project(db: Session, owner: User, title: str, description: str | None) -> Project:
    project = Project(title=title, description=description, owner_id=owner.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def list_projects(db: Session, owner: User) -> list[Project]:
    return list(db.scalars(select(Project).where(Project.owner_id == owner.id).order_by(Project.id)))


def get_owned_project(db: Session, owner: User, project_id: int) -> Project:
    project = db.get(Project, project_id)
    # чужой проект выглядит как несуществующий
    if not project or (project.owner_id != owner.id and owner.role != "admin"):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    return project


def delete_project(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()
