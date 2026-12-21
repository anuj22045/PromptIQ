
from data.database import (test_database_connection, get_database_engine, normalize_name, normalize_column_names, normalize_table_name)

import pandas as pd
from data.loader import load_dataset
from data.database import import_dataset
from sqlalchemy import inspect
from data.database import verify_imported_dataset
from data.database import drop_imported_dataset 

from uuid import uuid4
from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError

from data.database import (
    validate_dataset_owner,
    DatabaseOperationError
)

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



test_session_id = uuid4().hex

# ==========================================
# PHASE 3C - DATASET IMPORT TEST
# ==========================================

result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]

import_result = import_dataset(
    df,
    "sales.csv", test_session_id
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



# DATASET VERIFICATION TEST

verification = verify_imported_dataset(import_result, test_session_id)

print("\nDATASET VERIFICATION TEST")

print("Verified:", verification["verified"])
print("Table Name:", verification["table_name"])
print("Total Rows:", verification["total_rows"])
print("Total Columns:", verification["total_columns"])

print("\nPostgreSQL Column Types:")

for column, dtype in verification["column_types"].items():
    print(f"{column}: {dtype}")

assert verification["verified"] is True
assert verification["total_rows"] == 5
assert verification["total_columns"] == 6

assert verification["row_count_matches"] is True
assert verification["column_count_matches"] is True
assert verification["column_names_match"] is True

print("\nDataset verification test passed!")

# Test incorrect expected row count

incorrect_result = {
    **import_result,
    "total_rows": 100
}

failed_verification = verify_imported_dataset(
    incorrect_result, test_session_id
)

assert failed_verification["verified"] is False
assert failed_verification["row_count_matches"] is False

print("Row count mismatch test passed!")

print("\nAll Phase 3D tests passed!")



# ==========================================
# PHASE 3E - DATASET CLEANUP TEST
# ==========================================

result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]

# Create a temporary test table
cleanup_test = import_dataset(df, "cleanup_test.csv", test_session_id)

table_name = cleanup_test["table_name"]

engine = get_database_engine()

assert inspect(engine).has_table(
    table_name,
    schema="public"
)

print("\nDATASET CLEANUP TEST")

print("Table created:", table_name)

# Delete the table
cleanup_result = drop_imported_dataset(cleanup_test,  test_session_id)

assert cleanup_result["success"] is True

# Verify the table no longer exists
assert not inspect(engine).has_table(
    table_name,
    schema="public"
)

print("Table cleanup test passed!")

# Test repeated cleanup
result = drop_imported_dataset(cleanup_test, test_session_id)

assert result["success"] is True

print("Repeated cleanup test passed!")

# Test unauthorized table name
try:
    drop_imported_dataset({
        "table_name": "employees",
        "schema": "public"
    }, test_session_id)
except ValueError:
    print("Invalid table name test passed!")
else:
    raise AssertionError("Invalid table name was accepted.")

print("\nAll Phase 3E tests passed!")



# PHASE 3F - DATABASE ISOLATION TEST

# ==========================================
# PHASE 3F - DATABASE ISOLATION TEST
# ==========================================

session_a = uuid4().hex
session_b = uuid4().hex

dataset_a = import_dataset(df, "sales.csv", session_a)

try:

    dataset_b = import_dataset(df, "sales.csv", session_b)

    try:

        # TEST 1 - Unique dataset tables

        assert dataset_a["table_name"] != dataset_b["table_name"]

        print("Unique dataset table test passed!")

        # TEST 2 - Valid ownership

        assert validate_dataset_owner(dataset_a, session_a)

        assert validate_dataset_owner(dataset_b, session_b)

        print("Dataset ownership test passed!")

        # TEST 3 - Unauthorized verification

        try:
            verify_imported_dataset(dataset_a, session_b)

        except PermissionError:
            print("Unauthorized verification blocked!")

        else:
            raise AssertionError("Unauthorized access allowed.")

        # TEST 4 - Unauthorized deletion

        try:
            drop_imported_dataset(dataset_a, session_b)

        except PermissionError:
            print("Unauthorized deletion blocked!")

        else:
            raise AssertionError("Unauthorized deletion allowed.")

    finally:
        drop_imported_dataset(dataset_b, session_b)

finally:
    drop_imported_dataset(dataset_a, session_a)


# TEST 5 - Simulated database failure

with patch(
    "data.database.get_database_engine",
    side_effect=SQLAlchemyError("Simulated failure")
):

    try:
        import_dataset(df, "sales.csv", session_a)

    except DatabaseOperationError:
        print("Database error handling test passed!")

    else:
        raise AssertionError("Database error was not handled.")

print("\nAll Phase 3F tests passed!")
