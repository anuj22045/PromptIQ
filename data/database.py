
import os
import re
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from functools import lru_cache
from pathlib import Path
from uuid import uuid4
from data.profiler import classify_columns
from sqlalchemy import inspect, Table, MetaData, select, func
from functools import wraps
from sqlalchemy.exc import SQLAlchemyError


load_dotenv()


@lru_cache(maxsize=1)


def get_database_engine():

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME")
    )

    engine = create_engine(
        database_url,
        pool_pre_ping=True
    )

    return engine


def test_database_connection():

    engine = None

    try:
        engine = get_database_engine()

        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT current_database()")
            )

            database_name = result.scalar()

        return {
            "connected": True,
            "database": database_name,
            "error": None
        }

    except Exception as e:

        return {
            "connected": False,
            "database": None,
            "error": str(e)
        }

def normalize_name(name):
    name = str(name).strip().lower()

    name = re.sub(r"[^a-z0-9_]", "_", name)
    name = re.sub(r"_+", "_", name)
    name = name.strip("_")

    if not name:
        name="column"

    if name[0].isdigit():
        name="col_" + name

    return name[:63]


def normalize_column_names(dataframe):
    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset")

    if dataframe.empty:
        raise ValueError("the dataset is empty")

    normalized_df = dataframe.copy()
    normalized_columns=[]

    column_mapping=[]
    used_names=set()

    for column in dataframe.columns:
        base_name = normalize_name(column)
        new_name = base_name
        counter = 1

        while new_name in used_names:
            suffix = f"_{counter}"
            new_name = base_name[:63 - len(suffix)]+suffix
            counter+=1

        used_names.add(new_name)
        normalized_columns.append(new_name)

        column_mapping.append({
            "original": str(column),
            "normalized": new_name
        })

    normalized_df.columns = normalized_columns

    return{
        "dataframe": normalized_df,
        "column_mapping": column_mapping
    }

def normalize_table_name(file_name):
    table_name = Path(file_name).stem
    table_name = normalize_name(table_name)

    return table_name


# ==========================================
# PHASE 3F - DATABASE ERROR HANDLING
# ==========================================

class DatabaseOperationError(RuntimeError):
    pass


def handle_database_errors(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        try:
            return function(*args, **kwargs)

        except SQLAlchemyError as e:

            print(f"Database error: {type(e).__name__}")

            raise DatabaseOperationError(
                "Database operation failed. "
                "Please check the database connection and try again."
            ) from None

    return wrapper



# ==========================================
# SESSION OWNERSHIP VALIDATION
# ==========================================

def validate_session_id(session_id):

    if not isinstance(session_id, str) or not re.fullmatch(
        r"[0-9a-f]{32}", session_id
    ):
        raise ValueError("Invalid session ID.")


def validate_dataset_owner(import_result, session_id):

    validate_session_id(session_id)

    if not isinstance(import_result, dict):
        raise ValueError("Invalid dataset information.")

    table_name = import_result.get("table_name")

    if import_result.get("schema") != "public":
        raise ValueError("Invalid database schema.")

    if not isinstance(table_name, str) or not re.fullmatch(
        r"ds_[0-9a-f]{32}_[a-z][a-z0-9_]{0,13}_[0-9a-f]{12}",
        table_name
    ):
        raise ValueError("Invalid dataset table name.")

    if import_result.get("session_id") != session_id:
        raise PermissionError("Access to this dataset is denied.")

    if not table_name.startswith(f"ds_{session_id}_"):
        raise PermissionError("Dataset ownership mismatch.")

    return True



@handle_database_errors
def import_dataset(dataframe, file_name, session_id):

    validate_session_id(session_id)

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if dataframe.empty:
        raise ValueError("The dataset is empty.")

    normalized_result = normalize_column_names(dataframe)

    normalized_df = normalized_result["dataframe"]
    column_mapping = normalized_result["column_mapping"]

    column_groups = classify_columns(normalized_df)

    for column in column_groups["date"]:

        normalized_df[column] = pd.to_datetime(
            normalized_df[column],
            errors="raise"
        )

    # Generate session-specific table name
    base_name = normalize_table_name(file_name)[:14]

    unique_id = uuid4().hex[:12]

    table_name = f"ds_{session_id}_{base_name}_{unique_id}"

    engine = get_database_engine()

    with engine.begin() as connection:

        normalized_df.to_sql(
            name=table_name,
            con=connection,
            schema="public",
            if_exists="fail",
            index=False,
            chunksize=1000
        )

    return {
        "success": True,
        "session_id": session_id,
        "table_name": table_name,
        "schema": "public",
        "total_rows": normalized_df.shape[0],
        "total_columns": normalized_df.shape[1],
        "column_mapping": column_mapping
    }




# VERIFY IMPORTED DATASET
@handle_database_errors
def verify_imported_dataset(import_result, session_id):

    validate_dataset_owner(import_result, session_id)

    table_name = import_result["table_name"]
    schema = import_result["schema"]

    engine = get_database_engine()

    with engine.connect() as connection:

        inspector = inspect(connection)

        # Check whether the table exists
        if not inspector.has_table(table_name, schema=schema):
            raise ValueError("Imported table does not exist.")

        # Retrieve actual database columns
        columns = inspector.get_columns(
            table_name,
            schema=schema
        )

        column_names = [
            column["name"] for column in columns
        ]

        column_types = {
            column["name"]: str(column["type"])
            for column in columns
        }

        # Load table metadata
        table = Table(
            table_name,
            MetaData(),
            schema=schema,
            autoload_with=connection
        )

        # Count actual database rows
        total_rows = connection.execute(
            select(func.count()).select_from(table)
        ).scalar_one()

    expected_columns = [
        item["normalized"]
        for item in import_result["column_mapping"]
    ]

    row_count_matches = (
        total_rows == import_result["total_rows"]
    )

    column_count_matches = (
        len(column_names) == import_result["total_columns"]
    )

    column_names_match = (
        column_names == expected_columns
    )

    verified = (
        row_count_matches
        and column_count_matches
        and column_names_match
    )

    return {
        "verified": verified,
        "table_name": table_name,
        "schema": schema,
        "total_rows": total_rows,
        "total_columns": len(column_names),
        "column_names": column_names,
        "column_types": column_types,
        "row_count_matches": row_count_matches,
        "column_count_matches": column_count_matches,
        "column_names_match": column_names_match
    }


# ==========================================
# PHASE 3E - DATASET CLEANUP
# ==========================================


@handle_database_errors
def drop_imported_dataset(import_result, session_id):

    # Verify dataset ownership before deletion
    validate_dataset_owner(import_result, session_id)

    table_name = import_result["table_name"]
    schema = import_result["schema"]

    engine = get_database_engine()

    with engine.begin() as connection:

        table = Table(
            table_name,
            MetaData(),
            schema=schema
        )

        table.drop(
            connection,
            checkfirst=True
        )

    return {
        "success": True,
        "table_name": table_name,
        "message": "Dataset table cleanup completed."
    }
