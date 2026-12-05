def seed_demo_data(db):

    existing = db.execute(
        "SELECT COUNT(*) FROM machines"
    ).fetchone()[0]

    if existing > 0:
        return

    machines = [
        (
            "VB-001",
            "VBox Machine 01",
            "Astana Hub",
            "Online"
        ),
        (
            "VB-002",
            "VBox Machine 02",
            "Huawei Office",
            "Online"
        ),
        (
            "VB-003",
            "VBox Machine 03",
            "Business Center",
            "Offline"
        ),
        (
            "VB-004",
            "VBox Machine 04",
            "Office Center",
            "Maintenance"
        ),
        (
            "VB-005",
            "VBox Machine 05",
            "Coworking Space",
            "Online"
        )
    ]

    db.executemany(
        """
        INSERT INTO machines (
            machine_code,
            name,
            location,
            status
        )
        VALUES (?, ?, ?, ?)
        """,
        machines
    )

    products = [
        ("Coca-Cola", "Drinks", 500),
        ("Water", "Drinks", 300),
        ("Snickers", "Snacks", 450),
        ("Chips", "Snacks", 600),
        ("Coffee", "Drinks", 700)
    ]

    db.executemany(
        """
        INSERT OR IGNORE INTO products (
            name,
            category,
            price
        )
        VALUES (?, ?, ?)
        """,
        products
    )

    machine_rows = db.execute(
        """
        SELECT id, machine_code
        FROM machines
        ORDER BY machine_code
        """
    ).fetchall()

    product_rows = db.execute(
        """
        SELECT id, name, price
        FROM products
        """
    ).fetchall()

    machine_ids = {
        row["machine_code"]: row["id"]
        for row in machine_rows
    }

    product_ids = {
        row["name"]: row["id"]
        for row in product_rows
    }

    product_prices = {
        row["name"]: row["price"]
        for row in product_rows
    }

    stock_levels = {
        "VB-001": 17,
        "VB-002": 13,
        "VB-003": 8,
        "VB-004": 6,
        "VB-005": 18
    }

    inventory = []

    for code, quantity in stock_levels.items():

        for product in products:

            inventory.append(
                (
                    machine_ids[code],
                    product_ids[product[0]],
                    quantity,
                    20
                )
            )

    db.executemany(
        """
        INSERT INTO inventory (
            machine_id,
            product_id,
            quantity,
            capacity
        )
        VALUES (?, ?, ?, ?)
        """,
        inventory
    )

    sales = [
        ("VB-001", "Coca-Cola", 10),
        ("VB-001", "Water", 10),
        ("VB-002", "Snickers", 10),
        ("VB-002", "Chips", 10),
        ("VB-005", "Coffee", 5),
        ("VB-005", "Coca-Cola", 5)
    ]

    sales_rows = []

    for code, product, quantity in sales:

        total_amount = (
                product_prices[product] * quantity
        )

        sales_rows.append(
            (
                machine_ids[code],
                product_ids[product],
                quantity,
                total_amount
            )
        )

    db.executemany(
        """
        INSERT INTO sales (
            machine_id,
            product_id,
            quantity,
            total_amount
        )
        VALUES (?, ?, ?, ?)
        """,
        sales_rows
    )

    maintenance = [
        (
            machine_ids["VB-003"],
            "Connection issue",
            "Machine is not responding.",
            "High",
            "Pending"
        ),
        (
            machine_ids["VB-004"],
            "Scheduled maintenance",
            "Technical inspection required.",
            "Medium",
            "In Progress"
        )
    ]

    db.executemany(
        """
        INSERT INTO maintenance (
            machine_id,
            title,
            description,
            priority,
            status
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        maintenance
    )