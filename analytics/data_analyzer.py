import os

import numpy as np
import pandas as pd

from models.order import OrderStatus
from utils.exceptions import NoDataError


class ReportGenerator:

    def __init__(self, orders: list[dict], sold_items: list[dict]) -> None:
        self.orders = pd.DataFrame(orders, columns=["id", "status", "total_price", "created_at"])
        self.sold_items = pd.DataFrame(sold_items, columns=["product_name", "category", "quantity", "subtotal"])
        self.sales = self.orders[self.orders["status"] != OrderStatus.CANCELLED.value]

    def check_has_data(self) -> None:
        if self.sales.empty:
            raise NoDataError("There is no sales data to analyze")

    def get_summary(self) -> dict:
        self.check_has_data()
        return {
            "total_sales": round(float(self.sales["total_price"].sum()), 2),
            "total_orders": len(self.orders),
            "orders_by_status": {status: int(count) for status, count in self.orders["status"].value_counts().items()},
            "average_order": round(float(np.mean(self.sales["total_price"])), 2),
        }

    def get_products_sales(self) -> pd.DataFrame:
        self.check_has_data()
        return self.sold_items.groupby("product_name")[["quantity", "subtotal"]].sum()

    def get_top_products(self, limit: int = 5) -> dict:
        products_sales = self.get_products_sales()
        best_selling = products_sales["quantity"].sort_values(ascending=False).head(limit)
        highest_revenue = products_sales["subtotal"].sort_values(ascending=False).head(limit)
        return {
            "best_selling": {name: int(quantity) for name, quantity in best_selling.items()},
            "highest_revenue": {name: round(float(revenue), 2) for name, revenue in highest_revenue.items()},
        }

    def get_monthly_sales(self) -> dict[str, float]:
        self.check_has_data()
        months = pd.to_datetime(self.sales["created_at"]).dt.strftime("%Y-%m")
        monthly_sales = self.sales.groupby(months)["total_price"].sum()
        return {month: round(float(total), 2) for month, total in monthly_sales.items()}

    def get_sales_by_category(self) -> dict[str, float]:
        self.check_has_data()
        category_sales = self.sold_items.groupby("category")["subtotal"].sum().sort_values(ascending=False)
        return {category: round(float(total), 2) for category, total in category_sales.items()}

    def export_sales_report(self, file_path: str) -> str:
        report = self.get_products_sales().sort_values("subtotal", ascending=False).reset_index()
        report.columns = ["product_name", "quantity_sold", "revenue"]
        os.makedirs("exports", exist_ok=True)
        report.to_csv(file_path, index=False, encoding="utf-8-sig")
        return file_path
