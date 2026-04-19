# src/routers/tasks.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from src import models, schemas
from src.database import get_db

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

@router.post("/", response_model=schemas.Task, status_code=status.HTTP_201_CREATED)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    # 创建任务对象，排除 tags 字段（因为我们要单独处理）
    db_task = models.Task(**task.model_dump(exclude={"tags"}))
    db_task.set_tags(task.tags)  # 将列表转为逗号分隔字符串存入数据库
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    # 重要：返回前把字符串 tags 转回列表，否则 Pydantic 校验失败
    db_task.tags = db_task.get_tags()
    return db_task

@router.get("/", response_model=List[schemas.Task])
def read_tasks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    tasks = db.query(models.Task).offset(skip).limit(limit).all()
    # 为每个任务对象设置 tags 列表属性
    for task in tasks:
        task.tags = task.get_tags()
    return tasks

@router.get("/{task_id}", response_model=schemas.Task)
def read_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    db_task.tags = db_task.get_tags()
    return db_task

@router.put("/{task_id}", response_model=schemas.Task)
def update_task(task_id: int, task: schemas.TaskUpdate, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 更新非 tags 字段
    update_data = task.model_dump(exclude_unset=True, exclude={"tags"})
    for key, value in update_data.items():
        setattr(db_task, key, value)

    # 如果请求中包含 tags，更新数据库中的 tags 字符串
    if task.tags is not None:
        db_task.set_tags(task.tags)

    db.commit()
    db.refresh(db_task)
    db_task.tags = db_task.get_tags()
    return db_task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    db.delete(db_task)
    db.commit()
    return None