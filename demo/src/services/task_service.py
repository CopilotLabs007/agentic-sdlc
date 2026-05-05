"""Task service: business logic for task CRUD, ownership rules, and filtering."""

from datetime import date
from flask import abort
from ..models import Task, User
from ..extensions import db


def get_tasks_for_user(user_id: int, status: str = None, priority: str = None, q: str = None):
    """Return all tasks owned by or assigned to the given user, with optional filters."""
    query = Task.query.filter(
        (Task.owner_id == user_id) | (Task.assignee_id == user_id)
    )
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if q:
        query = query.filter(Task.title.ilike(f"%{q}%"))
    return query.order_by(Task.due_date.asc().nullslast(), Task.created_at.desc()).all()


def get_task_or_404(task_id: int) -> Task:
    """Return the task with the given ID, or abort with 404."""
    task = db.session.get(Task, task_id)
    if task is None:
        abort(404, description=f"Task {task_id} not found")
    return task


def create_task(owner_id: int, data: dict) -> Task:
    """Create and persist a new task owned by owner_id."""
    assignee_id = _resolve_assignee(data.get("assignee_email"))
    task = Task(
        title=data["title"],
        description=data.get("description"),
        priority=data.get("priority", "medium"),
        status="to-do",
        due_date=_parse_date(data.get("due_date")),
        owner_id=owner_id,
        assignee_id=assignee_id,
    )
    db.session.add(task)
    db.session.commit()
    return task


def update_task(task: Task, current_user_id: int, data: dict) -> Task:
    """Apply updates to a task, enforcing ownership rules."""
    is_owner = task.owner_id == current_user_id
    is_assignee = task.assignee_id == current_user_id

    if not is_owner and not is_assignee:
        abort(403)

    if is_owner:
        if "title" in data:
            task.title = data["title"]
        if "description" in data:
            task.description = data["description"]
        if "priority" in data:
            task.priority = data["priority"]
        if "due_date" in data:
            task.due_date = _parse_date(data["due_date"])
        if "assignee_email" in data:
            task.assignee_id = _resolve_assignee(data["assignee_email"])

    # Both owner and assignee can update status
    if "status" in data:
        task.status = data["status"]

    from datetime import datetime, timezone
    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return task


def delete_task(task: Task, current_user_id: int) -> None:
    """Delete a task; only the owner may delete."""
    if task.owner_id != current_user_id:
        abort(403)
    db.session.delete(task)
    db.session.commit()


def _resolve_assignee(email: str):
    """Return the user ID for an email, or None if email is blank/None."""
    if not email:
        return None
    user = User.query.filter_by(email=email).first()
    if user is None:
        abort(400, description=f"No registered user with email '{email}'")
    return user.id


def _parse_date(value: str):
    """Parse an ISO date string to a date object, or return None."""
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        abort(400, description=f"Invalid date format: '{value}'. Expected YYYY-MM-DD.")
