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