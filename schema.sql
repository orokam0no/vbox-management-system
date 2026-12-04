CREATE TABLE IF NOT EXISTS users (
                                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                                     name TEXT NOT NULL,
                                     email TEXT NOT NULL UNIQUE,
                                     password_hash TEXT NOT NULL,
                                     role TEXT NOT NULL DEFAULT 'Administrator',
                                     created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS machines (
                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                        machine_code TEXT NOT NULL UNIQUE,
                                        name TEXT NOT NULL,
                                        location TEXT NOT NULL,
                                        status TEXT NOT NULL DEFAULT 'Online'
                                        CHECK (status IN (
                                        'Online',
                                        'Offline',
                                        'Maintenance'
)),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );


CREATE TABLE IF NOT EXISTS products (
                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                        name TEXT NOT NULL UNIQUE,
                                        category TEXT NOT NULL,
                                        price INTEGER NOT NULL CHECK (price >= 0),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );


CREATE TABLE IF NOT EXISTS inventory (
                                         id INTEGER PRIMARY KEY AUTOINCREMENT,
                                         machine_id INTEGER NOT NULL,
                                         product_id INTEGER NOT NULL,
                                         quantity INTEGER NOT NULL DEFAULT 0,
                                         capacity INTEGER NOT NULL DEFAULT 20,
                                         updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                                         CHECK (capacity > 0),
    CHECK (quantity >= 0 AND quantity <= capacity),

    UNIQUE (machine_id, product_id),

    FOREIGN KEY (machine_id)
    REFERENCES machines(id),

    FOREIGN KEY (product_id)
    REFERENCES products(id)
    );


CREATE TABLE IF NOT EXISTS sales (
                                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                                     machine_id INTEGER NOT NULL,
                                     product_id INTEGER NOT NULL,
                                     quantity INTEGER NOT NULL CHECK (quantity > 0),
    total_amount INTEGER NOT NULL
    CHECK (total_amount >= 0),
    sold_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (machine_id)
    REFERENCES machines(id),

    FOREIGN KEY (product_id)
    REFERENCES products(id)
    );


CREATE TABLE IF NOT EXISTS maintenance (
                                           id INTEGER PRIMARY KEY AUTOINCREMENT,
                                           machine_id INTEGER NOT NULL,
                                           title TEXT NOT NULL,
                                           description TEXT NOT NULL,
                                           priority TEXT NOT NULL DEFAULT 'Medium'
                                           CHECK (priority IN (
                                           'Low',
                                           'Medium',
                                           'High'
)),
    status TEXT NOT NULL DEFAULT 'Pending'
    CHECK (status IN (
           'Pending',
           'In Progress',
           'Completed'
                     )),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,

    FOREIGN KEY (machine_id)
    REFERENCES machines(id)
    );