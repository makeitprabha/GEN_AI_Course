from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="FastAPI Basic CRUD App",
    description="Single-file FastAPI app demonstrating GET, POST, PUT, and DELETE endpoints.",
    version="1.0.0",
)


# Pydantic schema for POST and PUT request bodies
class TaskItem(BaseModel):
    title: str = Field(..., min_length=1, examples=["Learn FastAPI"])
    completed: bool = Field(default=False, examples=[False])


# Simple in-memory store so GET, POST, PUT, and DELETE work immediately in /docs
tasks_db: dict[int, TaskItem] = {
    1: TaskItem(title="Setup FastAPI & Uvicorn", completed=True),
    2: TaskItem(title="Test GET, POST, PUT, DELETE in /docs", completed=False),
}


# 1. Required Root Endpoint (GET /)
@app.get("/")
def read_root():
    return {
        "message": "Welcome to my FastAPI Basic App!",
        "docs_url": "/docs",
    }


# 2. Required Path Parameter Endpoint (GET /greet/{name})
@app.get("/greet/{name}")
def greet_user(name: str, role: str | None = None):
    greeting = f"Hello, {name}!"
    if role:
        greeting += f" Welcome aboard as {role}."
    return {
        "name": name,
        "role": role,
        "greeting": greeting,
    }


# 3. GET All Tasks (Read)
@app.get("/tasks")
def get_all_tasks():
    return {"count": len(tasks_db), "tasks": tasks_db}


# 4. GET Single Task by ID (Read)
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return {"id": task_id, "task": tasks_db[task_id]}


# 5. POST Create a New Task (Create)
@app.post("/tasks", status_code=201)
def create_task(item: TaskItem):
    next_id = max(tasks_db.keys(), default=0) + 1
    tasks_db[next_id] = item
    return {
        "message": "Task created successfully",
        "id": next_id,
        "task": item,
    }


# 6. PUT Update an Existing Task (Update)
@app.put("/tasks/{task_id}")
def update_task(task_id: int, updated_item: TaskItem):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    tasks_db[task_id] = updated_item
    return {
        "message": "Task updated successfully",
        "id": task_id,
        "task": updated_item,
    }


# 7. DELETE Remove a Task (Delete)
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks_db:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    deleted = tasks_db.pop(task_id)
    return {
        "message": "Task deleted successfully",
        "id": task_id,
        "deleted_task": deleted,
    }