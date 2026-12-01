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

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)

app.secret_key = os.environ.get(
    "VBOX_SECRET_KEY"
) or secrets.token_hex(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

DEMO_USER = {
    "name": "Administrator",
    "email": "demo@vbox.local",
    "password": generate_password_hash(
        os.environ.get("VBOX_DEMO_PASSWORD", "VBox2026")
    ),
    "role": "Administrator"
}


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


def validate_csrf():
    expected = session.get("csrf_token", "")
    received = request.form.get("csrf_token", "")

    if not expected or not secrets.compare_digest(
        expected, received
    ):
        abort(400)


@app.route("/")
def home():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template(
        "index.html",
        user=session["user"]
    )


@app.route("/login", methods=["GET", "POST"])
def login():

    if "user" in session:
        return redirect(url_for("home"))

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

        valid_password = check_password_hash(
            DEMO_USER["password"],
            password
        )

        if (
            email == DEMO_USER["email"]
            and valid_password
        ):

            session.clear()

            session["user"] = {
                "name": DEMO_USER["name"],
                "email": DEMO_USER["email"],
                "role": DEMO_USER["role"]
            }

            return redirect(url_for("home"))

        error = "Invalid email or password."

    return render_template(
        "login.html",
        error=error,
        email=email
    )


@app.route("/logout", methods=["POST"])
def logout():

    validate_csrf()

    session.clear()

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000
    )