import os

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

CHARTS_FOLDER = "exports/charts"


def save_chart(file_name: str) -> str:
    os.makedirs(CHARTS_FOLDER, exist_ok=True)
    file_path = f"{CHARTS_FOLDER}/{file_name}"
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()
    return file_path


def create_top_products_chart(best_selling: dict[str, int]) -> str:
    plt.figure(figsize=(9, 5))
    plt.bar(list(best_selling.keys()), list(best_selling.values()), color="steelblue")
    plt.title("Top Selling Products")
    plt.xlabel("Product")
    plt.ylabel("Quantity sold")
    plt.xticks(rotation=25, ha="right")
    return save_chart("top_products.png")


def create_monthly_sales_chart(monthly_sales: dict[str, float]) -> str:
    plt.figure(figsize=(9, 5))
    plt.plot(list(monthly_sales.keys()), list(monthly_sales.values()), marker="o", color="seagreen")
    plt.title("Sales by Month")
    plt.xlabel("Month")
    plt.ylabel("Sales (NIS)")
    plt.grid(alpha=0.3)
    return save_chart("monthly_sales.png")


def create_category_chart(category_sales: dict[str, float]) -> str:
    plt.figure(figsize=(7, 7))
    plt.pie(list(category_sales.values()), labels=list(category_sales.keys()), autopct="%1.1f%%", startangle=90)
    plt.title("Sales by Category")
    return save_chart("sales_by_category.png")
