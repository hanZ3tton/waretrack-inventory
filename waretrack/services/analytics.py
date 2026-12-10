import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from waretrack.exceptions import ValidationError  # noqa: E402
from waretrack.validators import validate_non_negative_integer  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "reports" / "generated"


def calculate_inventory_statistics(rows):
    quantities = np.array([row["total_stock"] for row in rows], dtype=np.int64)
    return {
        "total_products": int(quantities.size),
        "total_stock": int(np.sum(quantities)),
        "average_stock": float(np.mean(quantities)) if quantities.size else 0.0,
        "median_stock": float(np.median(quantities)) if quantities.size else 0.0,
        "stock_deviation": float(np.std(quantities)) if quantities.size else 0.0,
        "total_value": sum(row["total_stock"] * row["unit_price"] for row in rows),
        "low_stock": sum(row["total_stock"] <= row["minimum_stock"] for row in rows),
        "out_of_stock": sum(row["total_stock"] == 0 for row in rows),
    }


def recommend_restock(row, target_stock):
    validate_non_negative_integer(target_stock)
    if target_stock <= row["minimum_stock"]:
        raise ValidationError("Target stock must exceed minimum stock.")
    if row["total_stock"] <= row["minimum_stock"]:
        return max(0, target_stock - row["total_stock"])
    return 0


def _save_figure(figure, filename, output_dir):
    path = Path(output_dir) / filename
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        figure.tight_layout()
        figure.savefig(path, dpi=150)
        return path
    finally:
        plt.close(figure)


def generate_inventory_chart(rows, output_dir=OUTPUT_DIR):
    if not rows:
        raise ValidationError("No inventory data available.")
    figure, axis = plt.subplots(figsize=(10, 6))
    axis.bar([r["sku"] for r in rows], [r["total_stock"] for r in rows], label="Available")
    axis.plot([r["sku"] for r in rows], [r["minimum_stock"] for r in rows],
              color="orange", marker="o", label="Minimum")
    axis.set(title="Inventory Stock by SKU", xlabel="Product SKU", ylabel="Units")
    axis.tick_params(axis="x", labelrotation=45)
    axis.legend()
    return _save_figure(figure, "inventory.png", output_dir)


def aggregate_movements(transactions):
    totals = defaultdict(lambda: {"IN": 0, "OUT": 0})
    for transaction in transactions:
        # Stored timestamps are normalized to UTC ISO strings.
        day = transaction["created_at"][:10]
        totals[day][transaction["type"]] += transaction["quantity"]
    return dict(sorted(totals.items()))


def generate_movement_chart(transactions, output_dir=OUTPUT_DIR):
    totals = aggregate_movements(transactions)
    if not totals:
        raise ValidationError("No stock movement data available.")
    days = list(totals)
    figure, axis = plt.subplots(figsize=(10, 5))
    for movement in ("IN", "OUT"):
        axis.plot(days, [totals[day][movement] for day in days], marker="o", label=movement)
    axis.set(title="Daily Stock Movement", xlabel="Date (UTC)", ylabel="Units")
    axis.tick_params(axis="x", labelrotation=45)
    axis.legend()
    return _save_figure(figure, "movements.png", output_dir)


def generate_category_chart(rows, output_dir=OUTPUT_DIR):
    totals = defaultdict(int)
    for row in rows:
        totals[row["category"]] += row["total_stock"]
    totals = {name: qty for name, qty in totals.items() if qty > 0}
    if not totals:
        raise ValidationError("No positive stock to visualize.")
    figure, axis = plt.subplots(figsize=(7, 6))
    axis.pie(list(totals.values()), labels=list(totals), autopct="%1.1f%%")
    axis.set_title("Stock Distribution by Category")
    return _save_figure(figure, "categories.png", output_dir)


def export_inventory_csv(rows, output_dir=OUTPUT_DIR):
    path = Path(output_dir) / "inventory.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["sku", "name", "category", "unit_price", "minimum_stock", "total_stock"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row[key] for key in fields})
    return path
