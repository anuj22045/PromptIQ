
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

def import_dataset(dataframe, file_name):
    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("Invalid Dataset.")

    if dataframe.empty:
        raise ValueError("the dataset is empty")

    normalized_result = normalize_column_names(dataframe)

    normalized_df = normalized_result["dataframe"]
    column_mapping = normalized_result["column_mapping"]

    column_groups = classify_columns(normalized_df)

    for column in column_groups["date"]:
        normalized_df[column] = pd.to_datetime(
            normalized_df[column],
            errors="raise"
        )
    base_name = normalize_table_name(file_name)

    unique_id = uuid4().hex[:12]

    table_name = f"{base_name[:50]}_{unique_id}"

    engine = get_database_engine()

    with engine.begin() as connection:
        normalized_df.to_sql(
            name = table_name,
            con = connection,
            schema = "public",
            if_exists = "fail",
            index=False,
            chunksize=1000
        )
    return {
        "success":True,
        "table_name": table_name,
        "schema":"public",
        "total_rows": normalized_df.shape[0],
        "total_columns":normalized_df.shape[1],
        "column_mapping": column_mapping
    }