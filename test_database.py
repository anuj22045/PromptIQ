
from data.database import (test_database_connection, get_database_engine, normalize_name, normalize_column_names, normalize_table_name)

import pandas as pd
from data.loader import load_dataset
from data.database import import_dataset
from sqlalchemy import inspect


result = test_database_connection()

print("\nDATABASE CONNECTION TEST")

print("Connected:", result["connected"])
print("Database:", result["database"])
print("Error:", result["error"])

assert result["connected"] is True
assert result["database"] == "promptiq_analytics"

print("\nDatabase connection test passed!")


engine1 = get_database_engine()
engine2 = get_database_engine()

assert engine1 is engine2

print("Database enginer reusability test passed")

# print("\n All ph")





assert normalize_name("Product Name") == "product_name"
assert normalize_name("Total Revenue ($)") == "total_revenue"
assert normalize_name("Customer-ID") == "customer_id"
assert normalize_name("2026 Sales") == "col_2026_sales"
assert normalize_name("!!!") == "column"


print("\nIndividual name normalization test passed!")


# TEST 2 - Column name normalization

test_data = pd.DataFrame({
    "Product Name": ["Laptop", "Mobile"],
    "Total Revenue ($)": [55000, 30000],
    "Sale Date": ["2026-01-10", "2026-01-12"],
    "Profit %": [15, 12]
})

result = normalize_column_names(test_data)

normalized_df = result["dataframe"]

print("\nOriginal Columns:")
print(test_data.columns.tolist())

print("\nNormalized Columns:")
print(normalized_df.columns.tolist())

print("\nColumn Mapping:")
print(result["column_mapping"])

assert normalized_df.columns.tolist() == [
    "product_name",
    "total_revenue",
    "sale_date",
    "profit"
]

# Verify original dataset is unchanged
assert "Product Name" in test_data.columns

assert normalized_df.shape == test_data.shape

print("\nColumn normalization test passed!")


# TEST 3 - Duplicate normalized names

duplicate_data = pd.DataFrame(
    [[100, 200, 300]],
    columns=[
        "Total Sales",
        "Total-Sales",
        "total_sales"
    ]
)

result = normalize_column_names(duplicate_data)

assert result["dataframe"].columns.tolist() == [
    "total_sales",
    "total_sales_1",
    "total_sales_2"
]

print("Duplicate column name test passed!")


# TEST 4 - Table name normalization

table_name = normalize_table_name(
    "Sales Report 2026.xlsx"
)

assert table_name == "sales_report_2026"

print("Normalized Table Name:", table_name)

print("Table name normalization test passed!")


# TEST 5 - PostgreSQL identifier length

assert len(normalize_name("a" * 100)) == 63

print("Identifier length test passed!")

print("\nAll tests passed!")



# ==========================================
# PHASE 3C - DATASET IMPORT TEST
# ==========================================

result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]

import_result = import_dataset(
    df,
    "sales.csv"
)

print("\nDATASET IMPORT TEST")

print("Success:", import_result["success"])
print("Table Name:", import_result["table_name"])
print("Schema:", import_result["schema"])
print("Total Rows:", import_result["total_rows"])
print("Total Columns:", import_result["total_columns"])

print("\nColumn Mapping:")
print(import_result["column_mapping"])

assert import_result["success"] is True
assert import_result["total_rows"] == 5
assert import_result["total_columns"] == 6

# Verify table exists in PostgreSQL
engine = get_database_engine()

inspector = inspect(engine)

assert inspector.has_table(
    import_result["table_name"],
    schema="public"
)

print("\nPostgreSQL table creation test passed!")

print("All Phase 3C tests passed!")
