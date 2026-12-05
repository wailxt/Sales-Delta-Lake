import pandas as pd
from pathlib import Path
from deltalake import DeltaTable, write_deltalake


# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

BRONZE_PATH = PROJECT_ROOT / "data" / "delta_tables" / "bronze" / "sales"
SILVER_PATH = PROJECT_ROOT / "data" / "delta_tables" / "silver" / "sales"


# 2. Read Bronze data
bronze_table = DeltaTable(str(BRONZE_PATH))
sales_df = bronze_table.to_pandas(engine="datafusion")

print(sales_df)

# 3. Remove duplicate records
sales_df = sales_df.drop_duplicates()


# 4. Handle missing customer and product
sales_df["customer"] = sales_df["customer"].fillna("Unknown")
sales_df["product"] = sales_df["product"].fillna("Unknown")


# 5. Remove records with invalid quantities
sales_df = sales_df[sales_df["quantity"].isna() | (sales_df["quantity"] >= 0)]
sales_df = sales_df.reset_index(drop=True)

# 6. Write cleaned data into Silver Delta table
write_deltalake(
    str(SILVER_PATH),
    sales_df,
    mode="overwrite"
)


# 7. Verify Silver table
silver_table = DeltaTable(str(SILVER_PATH))
silver_df = silver_table.to_pandas(engine="datafusion")

print("Silver Delta Table created successfully!")
print("\nSilver dataset:")
print(silver_df)

print("\nSilver table version:", silver_table.version())
print("Total records:", len(silver_df))
print("\nRemaining missing values:")
print(silver_df.isnull().sum())
