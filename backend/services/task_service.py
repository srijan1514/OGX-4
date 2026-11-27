from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from backend.models.task import Task
from backend.schemas.task import TaskCreate, TaskUpdate

def create_task(db: Session, user_id: str, req: TaskCreate) -> Task:
    task = Task(
        user_id=user_id,
        title=req.title.strip(),
        description=req.description.strip(),
        category=req.category or "General",
        complexity=req.complexity or 1.0,
        status="CREATED",
        autonomy_mode=req.autonomy_mode or "balanced",
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

def list_user_tasks(db: Session, user_id: str) -> List[Task]:
    return db.query(Task).filter(Task.user_id == user_id).order_by(Task.created_at.desc()).all()

def get_user_task(db: Session, task_id: str, user_id: str) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task

def update_user_task(db: Session, task_id: str, user_id: str, req: TaskUpdate) -> Task:
    task = get_user_task(db, task_id, user_id)
    if req.title is not None:
        task.title = req.title.strip()
    if req.description is not None:
        task.description = req.description.strip()
    if req.category is not None:
        task.category = req.category
    if req.complexity is not None:
        task.complexity = req.complexity
    if req.status is not None:
        task.status = req.status
    if req.autonomy_mode is not None:
        task.autonomy_mode = req.autonomy_mode
    
    db.commit()
    db.refresh(task)
    return task

def delete_user_task(db: Session, task_id: str, user_id: str):
    task = get_user_task(db, task_id, user_id)
    db.delete(task)
    db.commit()
    return {"status": "ok", "message": "Task deleted successfully"}
