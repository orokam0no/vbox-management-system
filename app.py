import os
import secrets

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    abort
)

from werkzeug.security import check_password_hash

from database import (
    init_app,
    find_user_by_email,
    find_user_by_id,
    get_dashboard_stats,
    get_dashboard_machines,
    get_recent_activity
)


app = Flask(__name__)

app.secret_key = os.environ.get(
    "VBOX_SECRET_KEY"
) or secrets.token_hex(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)


# Initialize SQLite database

init_app(app)


# Currency formatting

@app.template_filter("currency")
def currency(value):

    if value is None:
        value = 0

    return f"₸ {float(value):,.0f}".replace(",", " ")


# CSRF protection

def csrf_token():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


def validate_csrf():

    expected = session.get("csrf_token", "")
    received = request.form.get("csrf_token", "")

    if not expected or not secrets.compare_digest(
            expected,
            received
    ):
        abort(400)


# Dashboard

@app.route("/")
def home():

    user_id = session.get("user_id")

    if user_id is None:
        return redirect(url_for("login"))

    user = find_user_by_id(user_id)

    if user is None:
        session.clear()
        return redirect(url_for("login"))

    stats = get_dashboard_stats()

    machines = get_dashboard_machines()

    activities = get_recent_activity()

    return render_template(
        "index.html",
        user=user,
        stats=stats,
        machines=machines,
        activities=activities
    )


# Login

@app.route("/login", methods=["GET", "POST"])
def login():

    user_id = session.get("user_id")

    if user_id is not None:

        if find_user_by_id(user_id) is not None:
            return redirect(url_for("home"))

        session.clear()

    error = None
    email = ""

    if request.method == "POST":

        validate_csrf()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        user = find_user_by_email(email)

        if user is not None and check_password_hash(
                user["password_hash"],
                password
        ):

            session.clear()

            session["user_id"] = user["id"]

            return redirect(url_for("home"))

        error = "Invalid email or password."

    return render_template(
        "login.html",
        error=error,
        email=email
    )


# Logout

@app.route("/logout", methods=["POST"])
def logout():

    validate_csrf()

    session.clear()

    return redirect(url_for("login"))


# Start server

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000
    )