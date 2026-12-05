
import pandas as pd
from pathlib import Path
from deltalake import DeltaTable, write_deltalake


# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

SILVER_PATH = PROJECT_ROOT / "data" / "delta_tables" / "silver" / "sales"
GOLD_PATH = PROJECT_ROOT / "data" / "delta_tables" / "gold"


# 2. Read Silver data
silver_table = DeltaTable(str(SILVER_PATH))
sales_df = silver_table.to_pandas(engine="datafusion")


# 3. Prepare data for revenue analysis
valid_sales = sales_df.dropna(subset=["price", "quantity"]).copy()

valid_sales["total_revenue"] = (
    valid_sales["price"] * valid_sales["quantity"]
)


# 4. Create business aggregations
gold_tables = {
    "sales_by_city": valid_sales.groupby("city", as_index=False).agg(
        total_revenue=("total_revenue", "sum"),
        total_orders=("order_id", "count"),
        total_quantity=("quantity", "sum")
    ),

    "sales_by_product": valid_sales.groupby("product", as_index=False).agg(
        total_revenue=("total_revenue", "sum"),
        total_orders=("order_id", "count"),
        total_quantity=("quantity", "sum")
    ),

    "sales_by_category": valid_sales.groupby("category", as_index=False).agg(
        total_revenue=("total_revenue", "sum"),
        total_orders=("order_id", "count"),
        total_quantity=("quantity", "sum")
    ),

    "daily_sales": valid_sales.groupby("order_date", as_index=False).agg(
        total_revenue=("total_revenue", "sum"),
        total_orders=("order_id", "count"),
        total_quantity=("quantity", "sum")
    )
}


# 5. Save each aggregation as a Gold Delta table
for table_name, table_df in gold_tables.items():

    table_path = GOLD_PATH / table_name

    write_deltalake(
        str(table_path),
        table_df,
        mode="overwrite"
    )

    print(f"{table_name} created successfully!")


# 6. Display the Gold results
print("\n========== GOLD ANALYTICS ==========")

for table_name in gold_tables:

    table_path = GOLD_PATH / table_name
    gold_table = DeltaTable(str(table_path))

    print(f"\n{table_name}:")
    print(gold_table.to_pandas(engine="datafusion"))
