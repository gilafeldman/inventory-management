from database import queries
from database.connection import get_connection
from models.inventory_transaction import InventoryTransaction, TransactionType
from models.product import Product
from services.product_service import ProductService
from utils.exceptions import InsufficientStockError
from utils.logger import get_logger

logger = get_logger(__name__)


class InventoryManager:

    def __init__(self) -> None:
        self.product_service = ProductService()

    def get_inventory(self) -> list[Product]:
        return self.product_service.get_all_products()

    def add_stock(self, product_id: int, quantity: int) -> Product:
        with get_connection() as connection:
            product = self.product_service.find_product(connection, product_id)
            queries.change_product_quantity(connection, product_id, quantity)
            queries.insert_transaction(
                connection, InventoryTransaction(product_id, TransactionType.STOCK_IN, quantity, "Stock added")
            )
            product.quantity += quantity
        logger.info(f"Stock added: {product}")
        return product

    def remove_stock(self, product_id: int, quantity: int) -> Product:
        with get_connection() as connection:
            product = self.product_service.find_product(connection, product_id)
            if quantity > product.quantity:
                raise InsufficientStockError(
                    f"Not enough stock for {product.name}: requested {quantity}, available {product.quantity}"
                )
            queries.change_product_quantity(connection, product_id, -quantity)
            queries.insert_transaction(
                connection, InventoryTransaction(product_id, TransactionType.STOCK_OUT, quantity, "Stock removed")
            )
            product.quantity -= quantity
        logger.info(f"Stock removed: {product}")
        return product

    def get_out_of_stock_products(self) -> list[Product]:
        with get_connection() as connection:
            return queries.get_out_of_stock_products(connection)

    def get_below_minimum_products(self) -> list[Product]:
        return self.product_service.get_low_stock_products()

    def get_transactions(self) -> list[InventoryTransaction]:
        with get_connection() as connection:
            return queries.get_transactions(connection)
