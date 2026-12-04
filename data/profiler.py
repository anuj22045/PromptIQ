import pandas as pd
import json
def extract_column_names(dataframe):
    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset")

    if dataframe.empty:
        raise ValueError("the dataset is empty")

    column_names = dataframe.columns.tolist()

    return column_names


def identify_column_types(dataframe):

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if dataframe.empty:
        raise ValueError("The dataset is empty.")

    column_types = {}

    for column in dataframe.columns:

        column_types[column] = str(dataframe[column].dtype)

    return column_types


# MISSING VALUES IDENTIFICATION


def identify_missing_values(dataframe):

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if dataframe.empty:
        raise ValueError("The dataset is empty.")

    missing_counts = dataframe.isna().sum()

    missing_percentage = (
        missing_counts / len(dataframe) * 100
    ).round(2)

    return {
        "total_missing_values": int(missing_counts.sum()),

        "missing_by_column": missing_counts.to_dict(),

        "missing_percentage": missing_percentage.to_dict()
    }

def identify_duplicate_rows(dataframe):

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if dataframe.empty:
        raise ValueError("The dataset is empty.")

    duplicate_count = int(dataframe.duplicated().sum())

    duplicate_percentage = round(
        duplicate_count / len(dataframe) * 100,
        2
    )

    return {
        "total_duplicate_rows": duplicate_count,

        "duplicate_percentage": duplicate_percentage
    }


# NUMERICAL STATISTICS
def generate_numerical_statistics(dataframe):

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if dataframe.empty:
        raise ValueError("The dataset is empty.")

    numerical_columns = dataframe.select_dtypes(
        include=["number"]
    ).columns

    statistics = {}

    for column in numerical_columns:

        values = dataframe[column]

        column_stats = {
            "min": values.min(),
            "max": values.max(),
            "mean": values.mean(),
            "median": values.median(),
            "std": values.std()
        }

        statistics[column] = {
            key: round(float(value), 2)
            if pd.notna(value) else None
            for key, value in column_stats.items()
        }

    return statistics

# COLUMN CLASSIFICATION

def classify_columns(dataframe):

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if dataframe.empty:
        raise ValueError("The dataset is empty.")

    column_groups = {
        "numerical": [],
        "categorical": [],
        "date": [],
        "boolean": [],
        "unknown": []
    }

    for column in dataframe.columns:

        values = dataframe[column]
        dtype = values.dtype

        # Boolean columns
        if pd.api.types.is_bool_dtype(dtype):

            column_groups["boolean"].append(column)

        # Numerical columns
        elif pd.api.types.is_numeric_dtype(dtype):

            column_groups["numerical"].append(column)

        # Existing datetime columns
        elif pd.api.types.is_datetime64_any_dtype(dtype):

            column_groups["date"].append(column)

        # Detect dates stored as text
        else:

            non_null_values = values.dropna()

            if non_null_values.empty:

                column_groups["unknown"].append(column)
                continue

            text_values = non_null_values.astype(str).str.strip()

            date_pattern = text_values.str.fullmatch(
                r"\d{4}-\d{2}-\d{2}"
            )

            if date_pattern.all():

                converted_dates = pd.to_datetime(
                    text_values,
                    format="%Y-%m-%d",
                    errors="coerce"
                )

                if converted_dates.notna().all():

                    column_groups["date"].append(column)
                    continue

            column_groups["categorical"].append(column)

    return column_groups


#complete dataset profile 

def generate_dataset_profile(dataframe):
    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if dataframe.empty:
        raise ValueError("The dataset is empty.")

    profile={
        "total_rows": dataframe.shape[0],
        "total_columns": dataframe.shape[1],
        "column_names": extract_column_names(dataframe),
        "column_types": identify_column_types(dataframe),
        "missing_values": identify_missing_values(dataframe),
        "duplicate_rows": identify_duplicate_rows(dataframe),
        "numerical_statistics": generate_numerical_statistics(
            dataframe),
        "column_groups": classify_columns(dataframe)
    }

    return profile


# GENERATE LLM DATASET CONTEXT


def generate_dataset_context(dataframe):

    profile = generate_dataset_profile(dataframe)

    dataset_context = json.dumps(
        profile,
        indent=4,
        default=str
    )

    return dataset_context