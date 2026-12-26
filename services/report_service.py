from analytics import charts
from analytics.data_analyzer import ReportGenerator
from database import queries
from database.connection import get_connection
from models.product import Product
from services.product_service import ProductService
from utils.logger import get_logger

logger = get_logger(__name__)


class ReportService:

    def __init__(self) -> None:
        self.product_service = ProductService()

    def create_report_generator(self) -> ReportGenerator:
        with get_connection() as connection:
            orders = queries.get_orders_for_report(connection)
            sold_items = queries.get_sold_items_for_report(connection)
        return ReportGenerator(orders, sold_items)

    def get_summary(self) -> dict:
        return self.create_report_generator().get_summary()

    def get_top_products(self) -> dict:
        return self.create_report_generator().get_top_products()

    def get_monthly_sales(self) -> dict[str, float]:
        return self.create_report_generator().get_monthly_sales()

    def get_sales_by_category(self) -> dict[str, float]:
        return self.create_report_generator().get_sales_by_category()

    def get_low_stock_products(self) -> list[Product]:
        return self.product_service.get_low_stock_products()

    def create_charts(self) -> list[str]:
        generator = self.create_report_generator()
        chart_files = [
            charts.create_top_products_chart(generator.get_top_products()["best_selling"]),
            charts.create_monthly_sales_chart(generator.get_monthly_sales()),
            charts.create_category_chart(generator.get_sales_by_category()),
        ]
        logger.info(f"Charts created: {chart_files}")
        return chart_files

    def export_sales_report(self, file_path: str = "exports/sales_report.csv") -> str:
        file_path = self.create_report_generator().export_sales_report(file_path)
        logger.info(f"Sales report exported to {file_path}")
        return file_path
