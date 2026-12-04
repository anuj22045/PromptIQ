import pandas as pd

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