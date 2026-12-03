from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps import get_current_user
from app.models import User
from app.modules.projects import service
from app.modules.projects.schemas import ProjectCreate, ProjectOut

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create(data: ProjectCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.create_project(db, user, data.title, data.description)


@router.get("", response_model=list[ProjectOut])
def list_(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.list_projects(db, user)


@router.get("/{project_id}", response_model=ProjectOut)
def get(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.get_owned_project(db, user, project_id)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    service.delete_project(db, service.get_owned_project(db, user, project_id))
