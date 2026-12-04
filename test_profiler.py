
from data.loader import load_dataset
# from data.profiler import extract_column_names
from data.profiler import (
    extract_column_names,
    identify_column_types
)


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