import sqlite3
from datetime import date

from models.customer import Customer
from models.inventory_transaction import InventoryTransaction
from models.order import Order, OrderStatus
from models.order_item import OrderItem
from models.product import Product


def insert_product(connection: sqlite3.Connection, product: Product) -> int:
    cursor = connection.execute(
        """
        INSERT INTO products (name, description, category, price, quantity, minimum_stock, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            product.name,
            product.description,
            product.category,
            product.price,
            product.quantity,
            product.minimum_stock,
            product.created_at.isoformat(),
        ),
    )
    return cursor.lastrowid


def get_product_by_id(connection: sqlite3.Connection, product_id: int) -> Product | None:
    row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        return None
    return Product.from_row(row)


def get_all_products(connection: sqlite3.Connection, sort_by: str | None = None) -> list[Product]:
    sql = "SELECT * FROM products"
    if sort_by == "price":
        sql += " ORDER BY price"
    elif sort_by == "quantity":
        sql += " ORDER BY quantity"
    else:
        sql += " ORDER BY id"
    rows = connection.execute(sql).fetchall()
    return [Product.from_row(row) for row in rows]


def search_products(
    connection: sqlite3.Connection,
    name: str | None,
    category: str | None,
    min_price: float | None,
    max_price: float | None,
) -> list[Product]:
    sql = "SELECT * FROM products WHERE 1 = 1"
    params: list = []
    if name:
        sql += " AND name LIKE ?"
        params.append(f"%{name}%")
    if category:
        sql += " AND category = ?"
        params.append(category)
    if min_price is not None:
        sql += " AND price >= ?"
        params.append(min_price)
    if max_price is not None:
        sql += " AND price <= ?"
        params.append(max_price)
    sql += " ORDER BY id"
    rows = connection.execute(sql, params).fetchall()
    return [Product.from_row(row) for row in rows]


def get_low_stock_products(connection: sqlite3.Connection) -> list[Product]:
    rows = connection.execute(
        "SELECT * FROM products WHERE quantity < minimum_stock ORDER BY quantity"
    ).fetchall()
    return [Product.from_row(row) for row in rows]


def get_out_of_stock_products(connection: sqlite3.Connection) -> list[Product]:
    rows = connection.execute("SELECT * FROM products WHERE quantity = 0 ORDER BY id").fetchall()
    return [Product.from_row(row) for row in rows]


def update_product(connection: sqlite3.Connection, product: Product) -> None:
    connection.execute(
        """
        UPDATE products
        SET name = ?, description = ?, category = ?, price = ?, quantity = ?, minimum_stock = ?
        WHERE id = ?
        """,
        (
            product.name,
            product.description,
            product.category,
            product.price,
            product.quantity,
            product.minimum_stock,
            product.id,
        ),
    )


def change_product_quantity(connection: sqlite3.Connection, product_id: int, amount: int) -> None:
    connection.execute("UPDATE products SET quantity = quantity + ? WHERE id = ?", (amount, product_id))


def delete_product(connection: sqlite3.Connection, product_id: int) -> None:
    connection.execute("DELETE FROM products WHERE id = ?", (product_id,))


def count_active_orders_of_product(connection: sqlite3.Connection, product_id: int) -> int:
    row = connection.execute(
        """
        SELECT COUNT(*) FROM order_items
        JOIN orders ON orders.id = order_items.order_id
        WHERE order_items.product_id = ? AND orders.status NOT IN (?, ?)
        """,
        (product_id, OrderStatus.DELIVERED.value, OrderStatus.CANCELLED.value),
    ).fetchone()
    return row[0]


def insert_customer(connection: sqlite3.Connection, customer: Customer) -> int:
    cursor = connection.execute(
        "INSERT INTO customers (full_name, email, phone, created_at) VALUES (?, ?, ?, ?)",
        (customer.full_name, customer.email, customer.phone, customer.created_at.isoformat()),
    )
    return cursor.lastrowid


def get_customer_by_id(connection: sqlite3.Connection, customer_id: int) -> Customer | None:
    row = connection.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if row is None:
        return None
    return Customer.from_row(row)


def get_customer_by_email(connection: sqlite3.Connection, email: str) -> Customer | None:
    row = connection.execute("SELECT * FROM customers WHERE email = ?", (email,)).fetchone()
    if row is None:
        return None
    return Customer.from_row(row)


def get_all_customers(connection: sqlite3.Connection) -> list[Customer]:
    rows = connection.execute("SELECT * FROM customers ORDER BY id").fetchall()
    return [Customer.from_row(row) for row in rows]


def search_customers(connection: sqlite3.Connection, name: str) -> list[Customer]:
    rows = connection.execute(
        "SELECT * FROM customers WHERE full_name LIKE ? ORDER BY full_name", (f"%{name}%",)
    ).fetchall()
    return [Customer.from_row(row) for row in rows]


def update_customer(connection: sqlite3.Connection, customer: Customer) -> None:
    connection.execute(
        "UPDATE customers SET full_name = ?, email = ?, phone = ? WHERE id = ?",
        (customer.full_name, customer.email, customer.phone, customer.id),
    )


def delete_customer(connection: sqlite3.Connection, customer_id: int) -> None:
    connection.execute("DELETE FROM customers WHERE id = ?", (customer_id,))


def count_orders_of_customer(connection: sqlite3.Connection, customer_id: int) -> int:
    row = connection.execute("SELECT COUNT(*) FROM orders WHERE customer_id = ?", (customer_id,)).fetchone()
    return row[0]


def insert_order(connection: sqlite3.Connection, order: Order) -> int:
    cursor = connection.execute(
        "INSERT INTO orders (customer_id, total_price, status, created_at) VALUES (?, ?, ?, ?)",
        (order.customer_id, order.total_price, order.status.value, order.created_at.isoformat()),
    )
    return cursor.lastrowid


def insert_order_item(connection: sqlite3.Connection, order_id: int, item: OrderItem) -> None:
    connection.execute(
        """
        INSERT INTO order_items (order_id, product_id, product_name, quantity, unit_price, subtotal)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (order_id, item.product_id, item.product_name, item.quantity, item.unit_price, item.subtotal),
    )


def build_order(connection: sqlite3.Connection, row: sqlite3.Row) -> Order:
    item_rows = connection.execute(
        "SELECT * FROM order_items WHERE order_id = ? ORDER BY id", (row["id"],)
    ).fetchall()
    return Order.from_row(row, [OrderItem.from_row(item_row) for item_row in item_rows])


def get_order_by_id(connection: sqlite3.Connection, order_id: int) -> Order | None:
    row = connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        return None
    return build_order(connection, row)


def get_orders(
    connection: sqlite3.Connection,
    status: OrderStatus | None = None,
    order_date: date | None = None,
) -> list[Order]:
    sql = "SELECT * FROM orders WHERE 1 = 1"
    params: list = []
    if status is not None:
        sql += " AND status = ?"
        params.append(status.value)
    if order_date is not None:
        sql += " AND date(created_at) = ?"
        params.append(order_date.isoformat())
    sql += " ORDER BY created_at DESC"
    rows = connection.execute(sql, params).fetchall()
    return [build_order(connection, row) for row in rows]


def get_orders_of_customer(connection: sqlite3.Connection, customer_id: int) -> list[Order]:
    rows = connection.execute(
        "SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC", (customer_id,)
    ).fetchall()
    return [build_order(connection, row) for row in rows]


def update_order_status(connection: sqlite3.Connection, order_id: int, status: OrderStatus) -> None:
    connection.execute("UPDATE orders SET status = ? WHERE id = ?", (status.value, order_id))


def insert_transaction(connection: sqlite3.Connection, transaction: InventoryTransaction) -> None:
    connection.execute(
        """
        INSERT INTO inventory_transactions (product_id, transaction_type, quantity, created_at, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            transaction.product_id,
            transaction.transaction_type.value,
            transaction.quantity,
            transaction.created_at.isoformat(),
            transaction.description,
        ),
    )


def get_transactions(connection: sqlite3.Connection) -> list[InventoryTransaction]:
    rows = connection.execute(
        "SELECT * FROM inventory_transactions ORDER BY created_at DESC, id DESC"
    ).fetchall()
    return [InventoryTransaction.from_row(row) for row in rows]


def get_orders_for_report(connection: sqlite3.Connection) -> list[dict]:
    rows = connection.execute("SELECT id, status, total_price, created_at FROM orders").fetchall()
    return [dict(row) for row in rows]


def get_sold_items_for_report(connection: sqlite3.Connection) -> list[dict]:
    rows = connection.execute(
        """
        SELECT order_items.product_name,
               COALESCE(products.category, 'Unknown') AS category,
               order_items.quantity,
               order_items.subtotal
        FROM order_items
        JOIN orders ON orders.id = order_items.order_id
        LEFT JOIN products ON products.id = order_items.product_id
        WHERE orders.status != ?
        """,
        (OrderStatus.CANCELLED.value,),
    ).fetchall()
    return [dict(row) for row in rows]
