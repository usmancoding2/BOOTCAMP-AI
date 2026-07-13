from fastapi import FastAPI, Flask, request
from flask_restx import Api, Resource, fields


app = FastAPI()
api = Api(
    app,
    title="FINISH PYTHON ASSIGNMENT",
    version="1.0",
    description="A Flask To-Do API that stores tasks in a Python list.",
    doc="/docs",
)

todos = []
next_id = 1

todo_model = api.model(
    "Todo",
    {
        "id": fields.Integer(readonly=True, description="Task ID"),
        "title": fields.String(required=True, description="Task title"),
        "completed": fields.Boolean(description="Task completion status"),
    },
)

todo_create_model = api.model(
    "TodoCreate",
    {
        "title": fields.String(
            required=True,
            description="Task title",
            example="Finish Python assignment",
        ),
    },
)

todo_update_model = api.model(
    "TodoUpdate",
    {
        "title": fields.String(description="Updated task title"),
        "completed": fields.Boolean(description="Updated completion status"),
    },
)


def find_todo(todo_id):
    for todo in todos:
        if todo["id"] == todo_id:
            return todo
    return None


def validate_json_body():
    data = request.get_json(silent=True)
    if data is None:
        api.abort(400, "Request body must be valid JSON")
    return data


@api.route("/")
class Home(Resource):
    def get(self):
        return {"message": "Welcome to the To-Do List REST API"}


@api.route("/todos")
class TodoList(Resource):
    @api.marshal_list_with(todo_model)
    def get(self):
        return todos

    @api.expect(todo_create_model, validate=True)
    @api.marshal_with(todo_model, code=201)
    def post(self):
        global next_id

        data = validate_json_body()
        title = data.get("title")

        if not isinstance(title, str) or not title.strip():
            api.abort(400, "Title is required")

        new_todo = {
            "id": next_id,
            "title": title.strip(),
            "completed": False,
        }
        todos.append(new_todo)
        next_id += 1

        return new_todo, 201


@api.route("/todos/<int:todo_id>")
@api.param("todo_id", "The task ID")
class TodoItem(Resource):
    @api.marshal_with(todo_model)
    def get(self, todo_id):
        todo = find_todo(todo_id)
        if todo is None:
            api.abort(404, "Task not found")

        return todo

    @api.expect(todo_update_model, validate=True)
    @api.marshal_with(todo_model)
    def put(self, todo_id):
        todo = find_todo(todo_id)
        if todo is None:
            api.abort(404, "Task not found")

        data = validate_json_body()

        if "title" in data:
            title = data["title"]
            if not isinstance(title, str) or not title.strip():
                api.abort(400, "Title must be a non-empty string")
            todo["title"] = title.strip()

        if "completed" in data:
            completed = data["completed"]
            if not isinstance(completed, bool):
                api.abort(400, "Completed must be true or false")
            todo["completed"] = completed

        return todo

    def delete(self, todo_id):
        todo = find_todo(todo_id)
        if todo is None:
            api.abort(404, "Task not found")

        todos.remove(todo)
        return {"message": "Task deleted successfully"}


if __name__ == "__main__":
    app.run(debug=True)
