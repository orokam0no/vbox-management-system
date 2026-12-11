import os
import sqlite3

from pathlib import Path
from flask import g
from werkzeug.security import generate_password_hash
from seed import seed_demo_data


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "vbox.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
        db.executescript(schema_file.read())

    seed_admin()
    seed_demo_data(db)
    db.commit()


def seed_admin():
    db = get_db()

    existing_user = db.execute(
        "SELECT id FROM users WHERE email = ?",
        ("demo@vbox.local",)
    ).fetchone()

    if existing_user is None:
        password = os.environ.get(
            "VBOX_DEMO_PASSWORD",
            "VBox2026"
        )

        password_hash = generate_password_hash(password)

        db.execute(
            """
            INSERT INTO users (
                name, email, password_hash, role
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                "Administrator",
                "demo@vbox.local",
                password_hash,
                "Administrator"
            )
        )


def find_user_by_email(email):
    db = get_db()

    return db.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()


def find_user_by_id(user_id):
    db = get_db()

    return db.execute(
        """
        SELECT id, name, email, role
        FROM users
        WHERE id = ?
        """,
        (user_id,)
    ).fetchone()


def get_dashboard_stats():
    db = get_db()

    total_machines = db.execute(
        "SELECT COUNT(*) FROM machines"
    ).fetchone()[0]

    online_machines = db.execute(
        """
        SELECT COUNT(*)
        FROM machines
        WHERE status = 'Online'
        """
    ).fetchone()[0]

    total_revenue = db.execute(
        """
        SELECT COALESCE(SUM(total_amount), 0)
        FROM sales
        """
    ).fetchone()[0]

    maintenance_count = db.execute(
        """
        SELECT COUNT(*)
        FROM maintenance
        WHERE status != 'Completed'
        """
    ).fetchone()[0]

    return {
        "total_machines": total_machines,
        "online_machines": online_machines,
        "total_revenue": total_revenue,
        "maintenance_count": maintenance_count
    }


def get_dashboard_machines():
    db = get_db()

    return db.execute(
        """
        SELECT
            m.id,
            m.machine_code,
            m.name,
            m.location,
            m.status,

            COALESCE(
                    CAST(
                            ROUND(
                                    SUM(i.quantity) * 100.0 /
                                    NULLIF(SUM(i.capacity), 0)
                            ) AS INTEGER
                    ),
                    0
            ) AS stock_level

        FROM machines AS m

                 LEFT JOIN inventory AS i
                           ON m.id = i.machine_id

        GROUP BY
            m.id,
            m.machine_code,
            m.name,
            m.location,
            m.status

        ORDER BY m.machine_code

            LIMIT 5
        """
    ).fetchall()


def get_recent_activity():
    db = get_db()

    return db.execute(
        """
        SELECT
            'sale' AS activity_type,
            'Sale recorded' AS title,

            p.name || ' - ' ||
            s.quantity || ' units at ' ||
            m.location AS description,

            s.sold_at AS activity_date

        FROM sales AS s

                 JOIN products AS p
                      ON s.product_id = p.id

                 JOIN machines AS m
                      ON s.machine_id = m.id

        UNION ALL

        SELECT
            'maintenance' AS activity_type,
            mt.title AS title,

            m.location || ' - ' ||
            mt.status AS description,

            mt.created_at AS activity_date

        FROM maintenance AS mt

                 JOIN machines AS m
                      ON mt.machine_id = m.id

        ORDER BY activity_date DESC, activity_type

            LIMIT 5
        """
    ).fetchall()


def get_all_machines():
    db = get_db()

    return db.execute(
        """
        SELECT
            m.id,
            m.machine_code,
            m.name,
            m.location,
            m.status,
            m.created_at,

            COALESCE(
                    CAST(
                            ROUND(
                                    SUM(i.quantity) * 100.0 /
                                    NULLIF(SUM(i.capacity), 0)
                            ) AS INTEGER
                    ),
                    0
            ) AS stock_level

        FROM machines AS m

                 LEFT JOIN inventory AS i
                           ON m.id = i.machine_id

        GROUP BY
            m.id,
            m.machine_code,
            m.name,
            m.location,
            m.status,
            m.created_at

        ORDER BY m.machine_code
        """
    ).fetchall()


def get_machine_by_id(machine_id):
    db = get_db()

    return db.execute(
        "SELECT * FROM machines WHERE id = ?",
        (machine_id,)
    ).fetchone()


def create_machine(machine_code, name, location, status):
    db = get_db()

    with db:
        db.execute(
            """
            INSERT INTO machines (
                machine_code, name, location, status
            )
            VALUES (?, ?, ?, ?)
            """,
            (machine_code, name, location, status)
        )


def update_machine(
        machine_id,
        machine_code,
        name,
        location,
        status
):
    db = get_db()

    with db:
        db.execute(
            """
            UPDATE machines

            SET
                machine_code = ?,
                name = ?,
                location = ?,
                status = ?

            WHERE id = ?
            """,
            (
                machine_code,
                name,
                location,
                status,
                machine_id
            )
        )


def delete_machine(machine_id):
    db = get_db()

    with db:
        db.execute(
            "DELETE FROM machines WHERE id = ?",
            (machine_id,)
        )


def get_inventory():
    db = get_db()

    return db.execute(
        """
        SELECT
            i.machine_id,
            i.product_id,
            m.machine_code,
            m.location,
            p.name AS product_name,
            i.quantity,
            i.capacity,

            CASE

                WHEN i.quantity = 0
                    THEN 'Out of stock'

                WHEN ROUND(
                             i.quantity * 100.0 /
                             NULLIF(i.capacity, 0)
                     ) <= 30
                    THEN 'Low stock'

                ELSE 'In stock'

                END AS status,

            COALESCE(
                    CAST(
                            ROUND(
                                    i.quantity * 100.0 /
                                    NULLIF(i.capacity, 0)
                            ) AS INTEGER
                    ),
                    0
            ) AS stock_level

        FROM inventory AS i

                 JOIN machines AS m
                      ON i.machine_id = m.id

                 JOIN products AS p
                      ON i.product_id = p.id

        ORDER BY m.machine_code, p.name
        """
    ).fetchall()


def get_inventory_stats():
    items = get_inventory()

    return {
        "total_capacity": sum(
            item["capacity"] for item in items
        ),

        "total_quantity": sum(
            item["quantity"] for item in items
        ),

        "low_stock": sum(
            1 for item in items
            if item["status"] == "Low stock"
        ),

        "out_of_stock": sum(
            1 for item in items
            if item["status"] == "Out of stock"
        )
    }


def update_inventory(machine_id, product_id, quantity):
    db = get_db()

    with db:
        item = db.execute(
            """
            SELECT quantity, capacity

            FROM inventory

            WHERE machine_id = ?
              AND product_id = ?
            """,
            (machine_id, product_id)
        ).fetchone()

        if item is None:
            raise ValueError("Inventory item not found.")

        if quantity < 0 or quantity > item["capacity"]:
            raise ValueError(
                "Quantity must be between zero and capacity."
            )

        db.execute(
            """
            UPDATE inventory

            SET quantity = ?

            WHERE machine_id = ?
              AND product_id = ?
            """,
            (quantity, machine_id, product_id)
        )


# Sales analytics

def get_sales_analytics(period="all"):
    db = get_db()

    periods = {
        "7": "-6 days",
        "30": "-29 days",
        "90": "-89 days"
    }

    condition = ""
    params = ()

    if period in periods:
        condition = """
            WHERE date(s.sold_at)
            BETWEEN date('now', ?)
            AND date('now')
        """

        params = (periods[period],)

    stats = db.execute(
        f"""
        SELECT
            COALESCE(SUM(s.total_amount), 0)
                AS total_revenue,

            COUNT(s.id)
                AS total_sales,

            COALESCE(SUM(s.quantity), 0)
                AS products_sold,

            COALESCE(AVG(s.total_amount), 0)
                AS average_transaction

        FROM sales AS s

        {condition}
        """,
        params
    ).fetchone()

    daily_revenue = db.execute(
        f"""
        SELECT
            date(s.sold_at) AS sale_date,
            SUM(s.total_amount) AS revenue

        FROM sales AS s

        {condition}

        GROUP BY date(s.sold_at)

        ORDER BY sale_date
        """,
        params
    ).fetchall()

    top_products = db.execute(
        f"""
        SELECT
            p.name AS product_name,
            SUM(s.quantity) AS quantity,
            SUM(s.total_amount) AS revenue

        FROM sales AS s

        JOIN products AS p
            ON s.product_id = p.id

        {condition}

        GROUP BY p.id, p.name

        ORDER BY quantity DESC, p.name

        LIMIT 5
        """,
        params
    ).fetchall()

    machine_revenue = db.execute(
        f"""
        SELECT
            m.machine_code,
            m.name,
            m.location,
            COUNT(s.id) AS total_sales,
            SUM(s.total_amount) AS revenue

        FROM sales AS s

        JOIN machines AS m
            ON s.machine_id = m.id

        {condition}

        GROUP BY
            m.id,
            m.machine_code,
            m.name,
            m.location

        ORDER BY revenue DESC
        """,
        params
    ).fetchall()

    sales_history = db.execute(
        f"""
        SELECT
            s.id,
            s.sold_at,
            m.machine_code,
            m.location,
            p.name AS product_name,
            s.quantity,
            s.total_amount

        FROM sales AS s

        JOIN machines AS m
            ON s.machine_id = m.id

        JOIN products AS p
            ON s.product_id = p.id

        {condition}

        ORDER BY s.sold_at DESC, s.id DESC

        LIMIT 100
        """,
        params
    ).fetchall()

    max_revenue = max(
        (row["revenue"] for row in daily_revenue),
        default=0
    ) or 1

    max_quantity = max(
        (row["quantity"] for row in top_products),
        default=0
    ) or 1

    return {
        "stats": stats,
        "daily_revenue": daily_revenue,
        "top_products": top_products,
        "machine_revenue": machine_revenue,
        "sales_history": sales_history,
        "max_revenue": max_revenue,
        "max_quantity": max_quantity,
        "period": period
    }


def init_app(app):
    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()