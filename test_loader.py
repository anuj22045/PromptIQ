from data.loader import load_csv
from data.loader import load_csv, load_excel, load_dataset, get_dataset_preview

df = load_csv("sales.csv")
print("\nCSV LOADING TEST")


print("\nDataset:")
print(df)

print("\nTotal Rows:", df.shape[0])
print("Total Columns:", df.shape[1])


assert df.shape == (5, 6)
assert df.iloc[0]["product"] == "Laptop"
assert df.iloc[0]["revenue"] == 55000

print("\nCSV loading test passed!")


# ==========================================
# PHASE 1B - EXCEL LOADING TEST
# ==========================================

df = load_excel("sales.xlsx")

print("\nEXCEL LOADING TEST")

print("\nDataset:")
print(df)

print("\nTotal Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

assert df.shape == (5, 6)
assert df.iloc[0]["product"] == "Laptop"
assert df.iloc[0]["revenue"] == 55000

print("\nExcel loading test passed!")




# ==========================================
# PHASE 1C - FILE VALIDATION TESTS
# ==========================================

from io import BytesIO


# TEST 1: Valid CSV

result = load_dataset("sales.csv")

assert result["success"] is True
assert result["dataframe"].shape == (5, 6)

print("TEST 1 PASSED: Valid CSV")


# TEST 2: Valid Excel

result = load_dataset("sales.xlsx")

assert result["success"] is True
assert result["dataframe"].shape == (5, 6)

print("TEST 2 PASSED: Valid Excel")


# TEST 3: Unsupported file

result = load_dataset("document.pdf")

assert result["success"] is False

print("TEST 3 PASSED:", result["error"])


# TEST 4: Missing file

result = load_dataset("missing.csv")

assert result["success"] is False

print("TEST 4 PASSED:", result["error"])


# TEST 5: No file provided

result = load_dataset(None)

assert result["success"] is False

print("TEST 5 PASSED:", result["error"])


# TEST 6: Empty CSV

empty_file = BytesIO(b"")
empty_file.name = "empty.csv"

result = load_dataset(empty_file)

assert result["success"] is False

print("TEST 6 PASSED:", result["error"])


# TEST 7: Corrupted Excel

corrupted_file = BytesIO(b"Invalid Excel content")
corrupted_file.name = "corrupted.xlsx"

result = load_dataset(corrupted_file)

assert result["success"] is False

print("TEST 7 PASSED:", result["error"])


print("\nAll file validation tests passed!")



# ==========================================
# PHASE 1D - DATASET PREVIEW TEST
# ==========================================

result = load_dataset("sales.csv")

assert result["success"] is True

df = result["dataframe"]

preview_result = get_dataset_preview(df)

print("\nDATASET PREVIEW TEST")

print("\nTotal Rows:", preview_result["total_rows"])

print("Total Columns:", preview_result["total_columns"])

print("\nColumn Names:")
print(preview_result["column_names"])

print("\nDataset Preview:")
print(preview_result["preview"])

assert preview_result["total_rows"] == 5
assert preview_result["total_columns"] == 6
assert len(preview_result["column_names"]) == 6
assert preview_result["preview"].shape == (5, 6)

# Test custom preview size

custom_preview = get_dataset_preview(df, rows=2)

assert custom_preview["preview"].shape == (2, 6)

print("\nCustom preview test passed!")
print("Dataset preview test passed!")