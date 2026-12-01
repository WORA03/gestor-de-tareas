import os
from functools import wraps
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from . import database

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE = BASE_DIR / "instance" / "tasks.db"

USERS = {
    "admin": generate_password_hash("admin123"),
    "docente": generate_password_hash("docente123"),
}

PRIORITY_LABELS = {
    "low": "Baja",
    "medium": "Media",
    "high": "Alta",
}

STATUS_LABELS = {
    "pending": "Pendiente",
    "in_progress": "En progreso",
    "done": "Completada",
}


def create_app(database_path=None, testing=False):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "cambia-esta-clave-en-produccion")
    app.config["TESTING"] = testing
    app.config["DATABASE_PATH"] = str(database_path or DEFAULT_DATABASE)

    database.init_db(app.config["DATABASE_PATH"])

    def login_required(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "username" not in session:
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped_view

    def valid_choice(value, choices):
        return value in choices

    def task_form_data(source):
        return {
            "title": (source.get("title") or "").strip(),
            "description": (source.get("description") or "").strip(),
            "priority": source.get("priority") or "medium",
            "status": source.get("status") or "pending",
        }

    def validate_task_form(data):
        errors = []
        if not data["title"]:
            errors.append("El título es obligatorio.")
        elif len(data["title"]) > 100:
            errors.append("El título no puede tener más de 100 caracteres.")
        if len(data["description"]) > 500:
            errors.append("La descripción no puede tener más de 500 caracteres.")
        if not valid_choice(data["priority"], database.PRIORITIES):
            errors.append("La prioridad seleccionada no es válida.")
        if not valid_choice(data["status"], database.STATUSES):
            errors.append("El estado seleccionado no es válido.")
        return errors

    @app.route("/")
    def index():
        if "username" in session:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            username = (request.form.get("username") or "").strip()
            password = request.form.get("password") or ""
            password_hash = USERS.get(username)
            if username and password_hash and check_password_hash(password_hash, password):
                session["username"] = username
                return redirect(url_for("dashboard"))
            error = "Usuario o contraseña incorrectos."
        return render_template("login.html", error=error)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        tasks = database.list_tasks(app.config["DATABASE_PATH"])
        return render_template(
            "dashboard.html",
            tasks=tasks,
            username=session["username"],
            priorities=database.PRIORITIES,
            statuses=database.STATUSES,
            priority_labels=PRIORITY_LABELS,
            status_labels=STATUS_LABELS,
            form_error=None,
        )

    @app.route("/tasks", methods=["POST"])
    @login_required
    def create_task():
        data = task_form_data(request.form)
        errors = validate_task_form(data)
        if errors:
            return render_template(
                "dashboard.html",
                tasks=database.list_tasks(app.config["DATABASE_PATH"]),
                username=session["username"],
                priorities=database.PRIORITIES,
                statuses=database.STATUSES,
                priority_labels=PRIORITY_LABELS,
                status_labels=STATUS_LABELS,
                form_error=" ".join(errors),
                form_data=data,
            ), 400

        database.create_task(
            app.config["DATABASE_PATH"],
            title=data["title"],
            description=data["description"],
            priority=data["priority"],
            status=data["status"],
        )
        return redirect(url_for("dashboard"))

    @app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_task(task_id):
        task = database.get_task(app.config["DATABASE_PATH"], task_id)
        if not task:
            abort(404)

        form_data = task
        form_error = None
        if request.method == "POST":
            form_data = task_form_data(request.form)
            errors = validate_task_form(form_data)
            if errors:
                form_error = " ".join(errors)
            else:
                database.update_task(
                    app.config["DATABASE_PATH"],
                    task_id,
                    title=form_data["title"],
                    description=form_data["description"],
                    priority=form_data["priority"],
                    status=form_data["status"],
                )
                return redirect(url_for("dashboard"))

        return render_template(
            "edit.html",
            task=task,
            form_data=form_data,
            form_error=form_error,
            username=session["username"],
            priorities=database.PRIORITIES,
            statuses=database.STATUSES,
            priority_labels=PRIORITY_LABELS,
            status_labels=STATUS_LABELS,
        )

    @app.route("/tasks/<int:task_id>/delete", methods=["POST"])
    @login_required
    def delete_task(task_id):
        if not database.delete_task(app.config["DATABASE_PATH"], task_id):
            abort(404)
        return redirect(url_for("dashboard"))

    return app


app = create_app()
