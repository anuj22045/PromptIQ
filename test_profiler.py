
from data.loader import load_dataset
# from data.profiler import extract_column_names
from data.profiler import (
    extract_column_names,
    identify_column_types,
    identify_missing_values,
    identify_duplicate_rows
)
import pandas as pd

# ==========================================
# PHASE 2A - COLUMN EXTRACTION TEST
# ==========================================

result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]

column_names = extract_column_names(df)

print("\nCOLUMN EXTRACTION TEST")

print("\nColumn Names:")

for column in column_names:
    print(column)

print("\nTotal Columns:", len(column_names))

assert column_names == [
    "product",
    "category",
    "revenue",
    "profit",
    "region",
    "sale_date"
]

assert len(column_names) == 6

print("\nColumn extraction test passed!")


# COLUMN DATA TYPE TEST

result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]

column_types = identify_column_types(df)

print("\nCOLUMN DATA TYPE TEST\n")

for column, dtype in column_types.items():

    print(f"{column}: {dtype}")

assert len(column_types) == 6
assert column_types["revenue"] == "int64"
assert column_types["profit"] == "int64"
assert column_types["product"] in ["object", "str", "string"]

print("\nColumn data type test passed!")



# DUPLICATE ROW IDENTIFICATION

# PHASE 2C - DATA QUALITY TEST


test_data = pd.DataFrame({
    "product": ["Laptop", "Mobile", "Chair", "Laptop", "Table"],
    "revenue": [55000, 30000, None, 55000, 12000],
    "profit": [8000, None, 1500, 8000, 2500]
})


# TEST 1 - Missing Values

missing_result = identify_missing_values(test_data)

print("\nMISSING VALUES TEST")

print("Total Missing Values:",
    missing_result["total_missing_values"])

print("Missing By Column:",
    missing_result["missing_by_column"])

print("Missing Percentage:",
    missing_result["missing_percentage"])

assert missing_result["total_missing_values"] == 2
assert missing_result["missing_by_column"]["revenue"] == 1
assert missing_result["missing_by_column"]["profit"] == 1
assert missing_result["missing_percentage"]["revenue"] == 20.0

print("Missing values test passed!")


# TEST 2 - Duplicate Rows

duplicate_result = identify_duplicate_rows(test_data)

print("\nDUPLICATE ROWS TEST")

print("Total Duplicate Rows:",
    duplicate_result["total_duplicate_rows"])

print("Duplicate Percentage:",
    duplicate_result["duplicate_percentage"])

assert duplicate_result["total_duplicate_rows"] == 1
assert duplicate_result["duplicate_percentage"] == 20.0

print("Duplicate rows test passed!")


# TEST 3 - Clean Dataset

result = load_dataset("sales.csv")

assert result["success"] is True

clean_df = result["dataframe"]

assert identify_missing_values(clean_df)["total_missing_values"] == 0
assert identify_duplicate_rows(clean_df)["total_duplicate_rows"] == 0

print("\nClean dataset test passed!")

print("\nAll Phase 2C tests passed!")
