
from pathlib import Path
from deltalake import DeltaTable


# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

BRONZE_PATH = PROJECT_ROOT / "data" / "delta_tables" / "bronze" / "sales"
SILVER_PATH = PROJECT_ROOT / "data" / "delta_tables" / "silver" / "sales"
GOLD_PATH = PROJECT_ROOT / "data" / "delta_tables" / "gold"


# 2. Load all tables
bronze_df = DeltaTable(str(BRONZE_PATH)).to_pandas(engine="datafusion")
silver_df = DeltaTable(str(SILVER_PATH)).to_pandas(engine="datafusion")


# 3. Validate Bronze
assert len(bronze_df) == 15, "Bronze record count is incorrect!"

print("PASS: Bronze contains 15 original records.")


# 4. Validate Silver
assert len(silver_df) == 13, "Silver record count is incorrect!"
assert not silver_df.duplicated().any(), "Silver contains duplicates!"
assert not (silver_df["quantity"] < 0).any(), "Silver contains negative quantities!"

print("PASS: Silver data quality checks passed.")


# 5. Validate Gold tables
gold_table_names = [
    "sales_by_city",
    "sales_by_product",
    "sales_by_category",
    "daily_sales"
]

gold_revenue_totals = []

for table_name in gold_table_names:

    table_path = GOLD_PATH / table_name

    assert table_path.exists(), f"{table_name} does not exist!"

    gold_df = DeltaTable(str(table_path)).to_pandas(engine="datafusion")

    assert not gold_df.empty, f"{table_name} is empty!"

    gold_revenue_totals.append(gold_df["total_revenue"].sum())

    print(f"PASS: {table_name} exists and contains data.")


# 6. Validate Gold consistency
assert all(
    abs(total - gold_revenue_totals[0]) < 0.001
    for total in gold_revenue_totals
), "Gold revenue totals do not match!"

print("\nPASS: All Gold revenue totals match.")


# 7. Final result
print("\n================================")
print("ALL PIPELINE VALIDATIONS PASSED!")
print("================================")
