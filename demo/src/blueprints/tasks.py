"""Tasks blueprint: CRUD endpoints for task management."""

from flask import Blueprint, request, jsonify, g, abort
from ..middleware import require_auth
from ..services import task_service
from ..models import Task

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("", methods=["GET"])
@require_auth
def list_tasks():
    """Return tasks owned by or assigned to the current user."""
    status = request.args.get("status")
    priority = request.args.get("priority")
    q = request.args.get("q")

    if status and status not in Task.STATUSES:
        abort(400, description=f"Invalid status. Must be one of: {', '.join(Task.STATUSES)}")
    if priority and priority not in Task.PRIORITIES:
        abort(400, description=f"Invalid priority. Must be one of: {', '.join(Task.PRIORITIES)}")

    tasks = task_service.get_tasks_for_user(
        g.current_user.id, status=status, priority=priority, q=q
    )
    return jsonify({"tasks": [t.to_dict() for t in tasks]})


@tasks_bp.route("", methods=["POST"])
@require_auth
def create_task():
    """Create a new task owned by the current user."""
    data = request.get_json(silent=True) or {}

    title = (data.get("title") or "").strip()
    if not title:
        abort(400, description="Title is required")
    if len(title) > 200:
        abort(400, description="Title must be 200 characters or fewer")

    description = (data.get("description") or "").strip()
    if len(description) > 2000:
        abort(400, description="Description must be 2000 characters or fewer")

    priority = data.get("priority", "medium")
    if priority not in Task.PRIORITIES:
        abort(400, description=f"Invalid priority. Must be one of: {', '.join(Task.PRIORITIES)}")

    task = task_service.create_task(g.current_user.id, {**data, "title": title, "description": description or None, "priority": priority})
    return jsonify({"task": task.to_dict()}), 201


@tasks_bp.route("/<int:task_id>", methods=["GET"])
@require_auth
def get_task(task_id):
    """Return a single task by ID."""
    task = task_service.get_task_or_404(task_id)
    if task.owner_id != g.current_user.id and task.assignee_id != g.current_user.id:
        abort(403)
    return jsonify({"task": task.to_dict()})


@tasks_bp.route("/<int:task_id>", methods=["PUT"])
@require_auth
def update_task(task_id):
    """Update a task (owner: all fields; assignee: status only)."""
    task = task_service.get_task_or_404(task_id)
    data = request.get_json(silent=True) or {}

    if "priority" in data and data["priority"] not in Task.PRIORITIES:
        abort(400, description=f"Invalid priority. Must be one of: {', '.join(Task.PRIORITIES)}")
    if "status" in data and data["status"] not in Task.STATUSES:
        abort(400, description=f"Invalid status. Must be one of: {', '.join(Task.STATUSES)}")

    updated = task_service.update_task(task, g.current_user.id, data)
    return jsonify({"task": updated.to_dict()})


@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
@require_auth
def delete_task(task_id):
    """Delete a task (owner only)."""
    task = task_service.get_task_or_404(task_id)
    task_service.delete_task(task, g.current_user.id)
    return jsonify({"message": "Task deleted"}), 200
