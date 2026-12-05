import pandas as pd
from pathlib import Path
from deltalake import write_deltalake, DeltaTable


# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = PROJECT_ROOT / "data" / "raw" / "sales.csv"
BRONZE_PATH = PROJECT_ROOT / "data" / "delta_tables" / "bronze" / "sales"


# 2. Read the raw CSV file
sales_df = pd.read_csv(CSV_PATH)

print("Raw sales data:")
print(sales_df)

# 3. Write data into a Delta Lake table
write_deltalake(
    str(BRONZE_PATH),
    sales_df,
    mode="overwrite"
)


print("\nData successfully written to Bronze!")


# 4. Read the Delta Lake table
bronze_table = DeltaTable(str(BRONZE_PATH))

print("\nDelta table version:", bronze_table.version())

print("\nData read from Delta Lake:")
print(bronze_table.to_pandas(engine="datafusion"))
