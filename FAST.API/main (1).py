"""
To-Do List REST API — FastAPI version
=======================================
Data is stored in a plain Python list (no database), as required.

Task schema:
    {
        "id": int,
        "title": str,
        "completed": bool
    }

Endpoints:
    POST   /todos        -> add a new task
    GET    /todos         -> retrieve all tasks
    GET    /todos/{id}    -> retrieve a single task
    PUT    /todos/{id}    -> update a task (title and/or completed)
    DELETE /todos/{id}    -> delete a task

Run with:
    uvicorn main:app --reload

Then open Swagger UI at:
    http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(
    title="To-Do List API",
    description="A simple To-Do List REST API built with FastAPI. Data is stored in-memory in a Python list.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# In-memory "database" — just a Python list, as required by the assignment
# ---------------------------------------------------------------------------
todos: list[dict] = []
next_id = 1  # simple auto-incrementing counter


# ---------------------------------------------------------------------------
# Request/response models
# ---------------------------------------------------------------------------

class TodoCreate(BaseModel):
    """Payload for creating a new task. 'completed' defaults to False."""
    title: str = Field(..., min_length=1, example="Finish Python assignment")
    completed: bool = Field(default=False, example=False)


class TodoUpdate(BaseModel):
    """
    Payload for updating a task. Both fields are optional so the client
    can update just the title, just the completed flag, or both.
    """
    title: Optional[str] = Field(default=None, min_length=1, example="Finish Python assignment (revised)")
    completed: Optional[bool] = Field(default=None, example=True)


class Todo(BaseModel):
    """Full task representation returned to clients."""
    id: int
    title: str
    completed: bool


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def find_todo(todo_id: int):
    for todo in todos:
        if todo["id"] == todo_id:
            return todo
    return None


# ---------------------------------------------------------------------------
# Question 1: POST /todos — add a new task
# ---------------------------------------------------------------------------

@app.post("/todos", response_model=Todo, status_code=201, tags=["Todos"])
def create_todo(payload: TodoCreate):
    global next_id
    new_todo = {
        "id": next_id,
        "title": payload.title,
        "completed": payload.completed,
    }
    todos.append(new_todo)
    next_id += 1
    return new_todo


# ---------------------------------------------------------------------------
# Question 2: GET /todos — retrieve all tasks
# ---------------------------------------------------------------------------

@app.get("/todos", response_model=list[Todo], tags=["Todos"])
def get_all_todos():
    return todos


# ---------------------------------------------------------------------------
# Question 3: GET /todos/{id} — retrieve a specific task
# ---------------------------------------------------------------------------

@app.get("/todos/{todo_id}", response_model=Todo, tags=["Todos"])
def get_todo(todo_id: int):
    todo = find_todo(todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail=f"Task with id {todo_id} not found.")
    return todo


# ---------------------------------------------------------------------------
# Question 4: PUT /todos/{id} — update title and/or completed status
# ---------------------------------------------------------------------------

@app.put("/todos/{todo_id}", response_model=Todo, tags=["Todos"])
def update_todo(todo_id: int, payload: TodoUpdate):
    todo = find_todo(todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail=f"Task with id {todo_id} not found.")

    if payload.title is not None:
        todo["title"] = payload.title
    if payload.completed is not None:
        todo["completed"] = payload.completed

    return todo


# ---------------------------------------------------------------------------
# Question 5: DELETE /todos/{id} — delete a task
# ---------------------------------------------------------------------------

@app.delete("/todos/{todo_id}", tags=["Todos"])
def delete_todo(todo_id: int):
    todo = find_todo(todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail=f"Task with id {todo_id} not found.")

    todos.remove(todo)
    return {"message": f"Task with id {todo_id} deleted successfully."}
