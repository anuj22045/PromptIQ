import pandas as pd
from pathlib import Path


def load_csv(file):
    dataframe = pd.read_csv(file)
    return dataframe


def load_excel(file):

    dataframe = pd.read_excel(
        file,
        engine="openpyxl"
    )

    return dataframe


def load_dataset(file):

    try:

        # Check whether a file is provided
        if file is None:
            raise ValueError("No file provided.")

        # Get file name
        if hasattr(file, "name"):
            file_name = file.name
        else:
            file_name = str(file)

        # Extract file extension
        extension = Path(file_name).suffix.lower()

        # Load dataset based on file type
        if extension == ".csv":
            dataframe = load_csv(file)

        elif extension == ".xlsx":
            dataframe = load_excel(file)

        else:
            raise ValueError(
                "Unsupported file format. Upload a CSV or XLSX file."
            )

        # Check for empty dataset
        if dataframe.empty:
            raise ValueError("The dataset is empty.")

        return {
            "success": True,
            "dataframe": dataframe,
            "file_name": file_name,
            "error": None
        }

    except pd.errors.EmptyDataError:

        error = "The uploaded file is empty."

    except pd.errors.ParserError:

        error = "The CSV file contains invalid formatting."

    except FileNotFoundError:

        error = "The specified file does not exist."

    except UnicodeDecodeError:

        error = "Unable to read the file encoding."

    except ValueError as e:

        error = str(e)

    except Exception:

        error = "Unable to load the dataset. The file may be corrupted."

    return {
        "success": False,
        "dataframe": None,
        "file_name": None,
        "error": error
    }


# dataset preview

def get_dataset_preview(dataframe, rows=5):
    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid Dataset.")

    if dataframe.empty:
        raise ValueError("the dataset is empty.")

    if not isinstance(rows, int) or rows <= 0:
        raise ValueError("preview rows must be a positive integer.")

    return {
        "total_rows": dataframe.shape[0],
        "total_columns": dataframe.shape[1],
        "column_names": dataframe.columns.tolist(),
        "preview": dataframe.head(rows)
    }