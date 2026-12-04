
from data.loader import load_dataset
# from data.profiler import extract_column_names
import json

from data.profiler import (
    extract_column_names,
    identify_column_types,
    identify_missing_values,
    identify_duplicate_rows,
    generate_numerical_statistics,
    classify_columns,
    generate_dataset_profile,
    generate_dataset_context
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



# NUMERICAL STATISTICS TEST
test_data = pd.DataFrame({
    "product": ["Laptop", "Mobile", "Chair", "Table", "Monitor"],
    "revenue": [10000, 20000, 30000, 40000, 50000],
    "profit": [1000, 2000, 3000, 4000, 5000]
})

statistics = generate_numerical_statistics(test_data)

print("\nNUMERICAL STATISTICS TEST")

for column, stats in statistics.items():

    print(f"\nColumn: {column}")

    for name, value in stats.items():

        print(f"{name}: {value}")


# TEST 1 - Verify numerical statistics

assert statistics["revenue"]["min"] == 10000
assert statistics["revenue"]["max"] == 50000
assert statistics["revenue"]["mean"] == 30000
assert statistics["revenue"]["median"] == 30000
assert statistics["revenue"]["std"] == 15811.39

print("\nNumerical statistics test passed!")


# TEST 2 - Ignore text columns

assert "product" not in statistics

print("Non-numerical column test passed!")


# TEST 3 - Dataset without numerical columns

text_data = pd.DataFrame({
    "product": ["Laptop", "Mobile"]
})

assert generate_numerical_statistics(text_data) == {}

print("Text-only dataset test passed!")


# TEST 4 - Handle missing values

missing_data = pd.DataFrame({
    "revenue": [10000, None, 30000]
})

result = generate_numerical_statistics(missing_data)

assert result["revenue"]["mean"] == 20000

print("Missing values test passed!")


# print("\nAll Phase 2D tests passed!")



# COLUMN CLASSIFICATION TEST
# TEST 1 - Sales dataset classification

result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]

column_groups = classify_columns(df)

print("\nCOLUMN CLASSIFICATION TEST\n")

for category, columns in column_groups.items():

    print(f"{category.title()}: {columns}")

assert column_groups["numerical"] == [
    "revenue", "profit"
]

assert column_groups["categorical"] == [
    "product", "category", "region"
]

assert column_groups["date"] == ["sale_date"]

print("\nSales dataset classification passed!")


# TEST 2 - Boolean and datetime columns

test_data = pd.DataFrame({
    "employee": ["Rahul", "Amit", "Priya"],
    "salary": [25000, 35000, 45000],
    "is_active": [True, False, True],
    "joining_date": pd.to_datetime([
        "2024-01-10",
        "2024-02-15",
        "2024-03-20"
    ])
})

result = classify_columns(test_data)

assert result["numerical"] == ["salary"]
assert result["categorical"] == ["employee"]
assert result["boolean"] == ["is_active"]
assert result["date"] == ["joining_date"]

print("Boolean and datetime classification passed!")


# TEST 3 - Empty column and invalid date

test_data = pd.DataFrame({
    "empty_column": [None, None],
    "invalid_date": ["2026-15-40", "2026-20-50"],
    "product": ["Laptop", "Mobile"]
})

result = classify_columns(test_data)

assert "empty_column" in result["unknown"]
assert "invalid_date" in result["categorical"]

print("Empty column and invalid date test passed!")


# DATASET PROFILE AND CONTEXT TEST
result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]


# TEST 1 - Complete dataset profile

profile = generate_dataset_profile(df)

assert profile["total_rows"] == 5
assert profile["total_columns"] == 6
assert len(profile["column_names"]) == 6

assert profile["missing_values"]["total_missing_values"] == 0

assert profile["duplicate_rows"]["total_duplicate_rows"] == 0

assert profile["column_groups"]["numerical"] == [
    "revenue", "profit"
]

assert profile["column_groups"]["date"] == [
    "sale_date"
]

print("\nComplete dataset profile test passed!")


# TEST 2 - Generate LLM context

context = generate_dataset_context(df)

assert isinstance(context, str)

parsed_context = json.loads(context)

assert parsed_context == profile

print("LLM dataset context test passed!")


# Display generated context

print("\nGENERATED DATASET CONTEXT\n")

print(context)