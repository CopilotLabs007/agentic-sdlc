"""Views blueprint: serves HTML pages via Jinja2 templates."""

from flask import Blueprint, render_template, redirect, url_for

views_bp = Blueprint("views", __name__)


@views_bp.route("/")
def index():
    return redirect(url_for("views.dashboard"))


@views_bp.route("/login")
def login():
    return render_template("login.html")


@views_bp.route("/register")
def register():
    return render_template("register.html")


@views_bp.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@views_bp.route("/tasks/new")
def new_task():
    return render_template("task_form.html", task=None)


@views_bp.route("/tasks/<int:task_id>")
def task_detail(task_id):
    return render_template("task_detail.html", task_id=task_id)


@views_bp.route("/tasks/<int:task_id>/edit")
def edit_task(task_id):
    return render_template("task_form.html", task_id=task_id)


@views_bp.route("/health")
def health():
    from flask import jsonify
    return jsonify({"status": "ok"})
