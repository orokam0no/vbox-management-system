import os
import secrets
import sqlite3

from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    abort,
    flash
)

from werkzeug.security import check_password_hash

from database import (
    init_app,
    find_user_by_email,
    find_user_by_id,
    get_dashboard_stats,
    get_dashboard_machines,
    get_recent_activity,
    get_all_machines,
    get_machine_by_id,
    create_machine,
    update_machine,
    delete_machine,
    get_inventory,
    get_inventory_stats,
    update_inventory,
    get_sales_analytics
)


app = Flask(__name__)

app.secret_key = os.environ.get(
    "VBOX_SECRET_KEY"
) or secrets.token_hex(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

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


# Authentication protection

def login_required(view):

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user_id = session.get("user_id")

        if user_id is None:
            return redirect(url_for("login"))

        user = find_user_by_id(user_id)

        if user is None:
            session.clear()
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


# Administrator protection

def admin_required(view):

    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):
        user = find_user_by_id(session["user_id"])

        if user is None or user["role"] != "Administrator":
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view


# Dashboard

@app.route("/")
@login_required
def home():
    user = find_user_by_id(session["user_id"])

    stats = get_dashboard_stats()
    machines = get_dashboard_machines()
    activities = get_recent_activity()
    all_machines = get_all_machines()

    machine_stats = {
        "total": len(all_machines),

        "online": sum(
            1 for machine in all_machines
            if machine["status"] == "Online"
        ),

        "offline": sum(
            1 for machine in all_machines
            if machine["status"] == "Offline"
        ),

        "maintenance": sum(
            1 for machine in all_machines
            if machine["status"] == "Maintenance"
        )
    }

    period = request.args.get("period", "all")

    if period not in ("7", "30", "90", "all"):
        period = "all"

    analytics = get_sales_analytics(period)

    return render_template(
        "index.html",
        user=user,
        stats=stats,
        machines=machines,
        activities=activities,
        all_machines=all_machines,
        machine_stats=machine_stats,
        inventory=get_inventory(),
        inventory_stats=get_inventory_stats(),
        analytics=analytics
    )


# Machine form validation

def read_machine_form():
    machine_code = request.form.get(
        "machine_code", ""
    ).strip().upper()

    name = request.form.get(
        "name", ""
    ).strip()

    location = request.form.get(
        "location", ""
    ).strip()

    status = request.form.get(
        "status", ""
    ).strip()

    if not machine_code or not name or not location:
        raise ValueError("Please complete all fields.")

    if (
            len(machine_code) > 30
            or len(name) > 100
            or len(location) > 150
    ):
        raise ValueError("One or more fields are too long.")

    if status not in (
            "Online",
            "Offline",
            "Maintenance"
    ):
        raise ValueError("Invalid machine status.")

    return machine_code, name, location, status


# Add machine

@app.route("/machines/add", methods=["POST"])
@admin_required
def machine_add():
    validate_csrf()

    try:
        machine_data = read_machine_form()

        create_machine(*machine_data)

        flash(
            "Machine added successfully.",
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    except sqlite3.IntegrityError:
        flash(
            "Machine ID already exists or data is invalid.",
            "error"
        )

    return redirect(
        url_for("home", page="machines")
    )


# Edit machine

@app.route(
    "/machines/<int:machine_id>/edit",
    methods=["POST"]
)
@admin_required
def machine_edit(machine_id):
    validate_csrf()

    machine = get_machine_by_id(machine_id)

    if machine is None:
        abort(404)

    try:
        machine_data = read_machine_form()

        update_machine(
            machine_id,
            *machine_data
        )

        flash(
            "Machine updated successfully.",
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    except sqlite3.IntegrityError:
        flash(
            "Machine ID already exists or data is invalid.",
            "error"
        )

    return redirect(
        url_for("home", page="machines")
    )


# Delete machine

@app.route(
    "/machines/<int:machine_id>/delete",
    methods=["POST"]
)
@admin_required
def machine_delete(machine_id):
    validate_csrf()

    machine = get_machine_by_id(machine_id)

    if machine is None:
        abort(404)

    try:
        delete_machine(machine_id)

        flash(
            "Machine deleted successfully.",
            "success"
        )

    except sqlite3.IntegrityError:
        flash(
            "Cannot delete this machine because it has "
            "related inventory, sales or maintenance records.",
            "error"
        )

    return redirect(
        url_for("home", page="machines")
    )


# Inventory management

@app.route(
    "/inventory/<int:machine_id>/<int:product_id>/update",
    methods=["POST"]
)
@admin_required
def inventory_update(machine_id, product_id):
    validate_csrf()

    try:
        quantity = int(
            request.form.get("quantity", "")
        )

        update_inventory(
            machine_id,
            product_id,
            quantity
        )

        flash(
            "Inventory updated successfully.",
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    except sqlite3.IntegrityError:
        flash(
            "Unable to update inventory.",
            "error"
        )

    return redirect(
        url_for("home", page="inventory")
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