import sqlite3
import os
from flask_login import login_user, logout_user, current_user
from models import User
from werkzeug.security import check_password_hash
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    current_app
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from functools import wraps


# Create authentication blueprint
auth_bp = Blueprint("auth", __name__)


# Connect to existing Smart Find database
def get_db_connection():

    db_path = os.path.join(
        current_app.root_path,
        "instance",
        "smartfind.db"
    )

    connection = sqlite3.connect(db_path)

    connection.row_factory = sqlite3.Row

    return connection


# Check whether user is logged in
def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.", "warning")

            return redirect(url_for("auth.login"))

        return route_function(*args, **kwargs)

    return wrapper


# =================================
# USER REGISTRATION
# =================================

@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not name or not email or not password:
            flash("All fields are required.", "danger")

            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash(
                "Password must contain at least 8 characters.",
                "danger"
            )

            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")

            return redirect(url_for("auth.register"))

        connection = get_db_connection()

        try:

            existing_user = connection.execute(
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:

                flash("Email already registered.", "danger")

                return redirect(url_for("auth.register"))

            hashed_password = generate_password_hash(password)

            connection.execute(
                """
                INSERT INTO users
                (name, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (name, email, hashed_password, "user")
            )

            connection.commit()

            flash(
                "Registration successful! Please login.",
                "success"
            )

            return redirect(url_for("auth.login"))

        finally:
            connection.close()

    return render_template("register.html")


# =================================
# USER LOGIN
# =================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):

            login_user(user)

            session["user_name"] = user.name
            session["user_role"] = user.role

            flash("Login successful!", "success")

            return redirect(url_for("auth.dashboard"))

        flash("Invalid email or password", "danger")

        return redirect(url_for("auth.login"))

    return render_template("login.html")


# =================================
# USER DASHBOARD
# =================================

@auth_bp.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        name=session.get("user_name")
    )


# =================================
# USER LOGOUT
# =================================

@auth_bp.route("/logout")
@login_required
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("auth.login"))