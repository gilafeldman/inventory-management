import csv
import os
import sqlite3

from database import queries
from database.connection import get_connection
from models.inventory_transaction import InventoryTransaction, TransactionType
from models.product import Product
from schemas.product_schema import ProductCreate, ProductUpdate
from utils.exceptions import ConflictError, InvalidDataError, ProductNotFoundError
from utils.logger import get_logger

logger = get_logger(__name__)


class ProductService:

    def create_product(self, data: ProductCreate) -> Product:
        with get_connection() as connection:
            product = self._add_product(connection, data)
        logger.info(f"Product created: {product}")
        return product

    def get_all_products(self, sort_by: str | None = None) -> list[Product]:
        with get_connection() as connection:
            return queries.get_all_products(connection, sort_by)

    def get_product(self, product_id: int) -> Product:
        with get_connection() as connection:
            return self.find_product(connection, product_id)

    def search_products(
        self,
        name: str | None,
        category: str | None,
        min_price: float | None,
        max_price: float | None,
    ) -> list[Product]:
        with get_connection() as connection:
            return queries.search_products(connection, name, category, min_price, max_price)

    def get_low_stock_products(self) -> list[Product]:
        with get_connection() as connection:
            return queries.get_low_stock_products(connection)

    def update_product(self, product_id: int, data: ProductUpdate) -> Product:
        with get_connection() as connection:
            product = self.find_product(connection, product_id)
            old_quantity = product.quantity
            for field, value in data.model_dump(exclude_none=True).items():
                setattr(product, field, value)
            queries.update_product(connection, product)
            difference = product.quantity - old_quantity
            if difference != 0:
                transaction_type = TransactionType.STOCK_IN if difference > 0 else TransactionType.STOCK_OUT
                queries.insert_transaction(
                    connection, InventoryTransaction(product.id, transaction_type, abs(difference), "Product update")
                )
        logger.info(f"Product updated: {product}")
        return product

    def delete_product(self, product_id: int) -> None:
        with get_connection() as connection:
            self.find_product(connection, product_id)
            if queries.count_active_orders_of_product(connection, product_id) > 0:
                raise ConflictError(f"Product {product_id} has active orders and cannot be deleted")
            queries.delete_product(connection, product_id)
        logger.info(f"Product {product_id} deleted")

    def import_from_csv(self, file_path: str) -> list[Product]:
        if not file_path.endswith(".csv"):
            raise InvalidDataError("The file must be a CSV file")
        try:
            with open(file_path, encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
        except FileNotFoundError:
            raise InvalidDataError(f"File not found: {file_path}")
        if not rows:
            raise InvalidDataError("The file has no products")

        products = []
        with get_connection() as connection:
            for line_number, row in enumerate(rows, start=2):
                try:
                    data = ProductCreate(**row)
                except ValueError:
                    raise InvalidDataError(f"Invalid product data in line {line_number}")
                products.append(self._add_product(connection, data))
        logger.info(f"{len(products)} products imported from {file_path}")
        return products

    def export_to_csv(self, file_path: str = "exports/products.csv") -> str:
        products = self.get_all_products()
        os.makedirs("exports", exist_ok=True)
        with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "name", "description", "category", "price", "quantity", "minimum_stock", "created_at"])
            for product in products:
                writer.writerow([
                    product.id,
                    product.name,
                    product.description,
                    product.category,
                    product.price,
                    product.quantity,
                    product.minimum_stock,
                    product.created_at.isoformat(),
                ])
        logger.info(f"Products exported to {file_path}")
        return file_path

    def find_product(self, connection: sqlite3.Connection, product_id: int) -> Product:
        product = queries.get_product_by_id(connection, product_id)
        if product is None:
            raise ProductNotFoundError(f"Product {product_id} not found")
        return product

    def _add_product(self, connection: sqlite3.Connection, data: ProductCreate) -> Product:
        product = Product(**data.model_dump())
        product.id = queries.insert_product(connection, product)
        if product.quantity > 0:
            queries.insert_transaction(
                connection, InventoryTransaction(product.id, TransactionType.STOCK_IN, product.quantity, "Initial stock")
            )
        return product
