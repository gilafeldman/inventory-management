import os

from database.connection import get_connection
from utils.logger import get_logger

logger = get_logger(__name__)

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    description TEXT,
    category TEXT,
    price REAL,
    quantity INTEGER,
    minimum_stock INTEGER,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    full_name TEXT,
    email TEXT UNIQUE,
    phone TEXT,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    total_price REAL,
    status TEXT,
    created_at TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers (id)
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    product_name TEXT,
    quantity INTEGER,
    unit_price REAL,
    subtotal REAL,
    FOREIGN KEY (order_id) REFERENCES orders (id),
    FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS inventory_transactions (
    id INTEGER PRIMARY KEY,
    product_id INTEGER,
    transaction_type TEXT,
    quantity INTEGER,
    created_at TEXT,
    description TEXT,
    FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE SET NULL
);
"""


def create_tables() -> None:
    os.makedirs("data", exist_ok=True)
    with get_connection() as connection:
        connection.executescript(CREATE_TABLES_SQL)
    logger.info("Database tables are ready")
