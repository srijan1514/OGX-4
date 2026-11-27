from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from backend.services.task_service import (
    create_task,
    list_user_tasks,
    get_user_task,
    update_user_task,
    delete_user_task,
)
from backend.api.deps import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_new_task(req: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = create_task(db, current_user.id, req)
    return TaskResponse.model_validate(task)

@router.get("", response_model=List[TaskResponse])
def get_all_tasks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    tasks = list_user_tasks(db, current_user.id)
    return [TaskResponse.model_validate(t) for t in tasks]

@router.get("/{task_id}", response_model=TaskResponse)
def get_single_task(task_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = get_user_task(db, task_id, current_user.id)
    return TaskResponse.model_validate(task)

@router.put("/{task_id}", response_model=TaskResponse)
def update_existing_task(task_id: str, req: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = update_user_task(db, task_id, current_user.id, req)
    return TaskResponse.model_validate(task)

@router.delete("/{task_id}")
def remove_task(task_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return delete_user_task(db, task_id, current_user.id)
