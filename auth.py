from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required

from extensions import db
from models import User

# A Blueprint groups related routes together. "auth" becomes a prefix
# for these route names internally (e.g. "auth.login"), which is why
# extensions.py referenced login_view = "auth.login" earlier.
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Basic validation - in a bigger app you'd use a proper form
        # library (e.g. WTForms) for this, but this keeps things simple.
        if not username or not email or not password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if User.query.filter_by(username=username).first():
            flash("That username is already taken.", "error")
            return render_template("register.html")

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
            return render_template("register.html")

        new_user = User(username=username, email=email)
        new_user.set_password(password)  # hashes it - see models.py
        db.session.add(new_user)
        db.session.commit()

        flash("Account created! Please log in.", "success")
        return redirect(url_for("auth.login"))

    # GET request - just show the empty registration form
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        # check_password_hash safely compares the submitted password
        # against the stored hash - it never compares plain text.
        if user is None or not user.check_password(password):
            flash("Invalid username or password.", "error")
            return render_template("login.html")

        login_user(user)  # tells Flask-Login this user is now authenticated
        return redirect(url_for("chat.index"))

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required  # can't log out if you were never logged in
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
