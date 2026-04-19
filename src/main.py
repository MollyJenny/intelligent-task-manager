# src/main.py
from fastapi import FastAPI
from src.database import engine, Base
from src.routers import tasks, ai

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Intelligent Task Management System")

# 注册路由
app.include_router(tasks.router)
app.include_router(ai.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Intelligent Task Management System"}