import os
from datetime import datetime
import config
import logging
from sqlalchemy import create_engine
from typing import Optional, List
import pandas as pd

def create_log_directory(fileName):
    if not os.path.exists(f'{fileName}'):
        os.makedirs(f'{fileName}')


def logging_output(filename="Automation"):
    create_log_directory('Logs')
    logFileName = f'Logs//{filename}_{datetime.today().strftime("%Y%m%d%H%M%S")}.log'
    logging.basicConfig(filename=f'{logFileName}', format='%(asctime)s %(levelname)s: %(message)s', filemode='w')
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    return logger, logFileName




def insert_dataframe_into_table(data: pd.DataFrame, table: str, schema: str = 'public', if_exists: str = 'append'):
    """Insert Pandas Dataframe into Postgres table.
    Table is created if it doesn't exist and appends records if it does exist
    to_sql doesn't return anything; for more options:
    https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.to_sql.html

    Args:
        data (pd.DataFrame): Dataframe with columns that correspond to PostgreSQL columns
        table (str): Name of table to insert into / append / overwrite
        if_exists (str): Behaviour when the table exists. Default append rows. Or 'replace' or 'fail'

    Raises:
        e: Error if cannot push to database
    """
    print(f"Appending {len(data)} rows to table {table}")
    logging.info(f"Appending {len(data)} rows to table {table}")
    connection_string = f"postgresql+psycopg2://{config.postgres_user}:{config.postgres_password}@{config.postgres_host}:{config.postgres_port}/{config.postgres_database}"  # noqa: E501
    engine = create_engine(connection_string, echo=True)
    with engine.connect() as connection:
        try:
            data.to_sql(table, connection, schema=schema, if_exists=if_exists, index=False)
            logging.info(f"Table {table} has been updated")
        except Exception as e:
            logging.exception("Could not load data to table")
            raise e


def insert_csv_into_table(file_path: str, table: str, schema: str = 'public', sep: str = ",", column_names: Optional[List[str]] = None, if_exists: str = 'append'):
    """Insert CSV data into Postgres table.
    Table is created if it doesn't exist and appends records if it does exist

    Args:
        file_path (str): path to csv file
        table (str): name of destination postgres table
        schema (str, optional): postgres schema. Defaults to 'public'.
        sep (str, optional): seperator / delimiter of the csv format. Defaults to ",".
        column_names (Optional[List[str]], optional): Override csv colun names if present. Defaults to None.
        if_exists (str): Behaviour when the table exists. Default append rows. Or 'replace' or 'fail'

    Raises:
        e: Error if cannot read from file or push to database
    """
    print(f"Loading csv from {file_path} to table {table}")
    logging.info(f"Loading csv from {file_path} to table {table}")
    try:
        with open(file_path) as f:
            df = pd.read_csv(f, sep=sep, names=column_names, skiprows=[0])
    except Exception as e:
        logging.exception(f"Could not Read csv from file {file_path}")
        raise e

    insert_dataframe_into_table(df, table, schema, if_exists)
    logging.info(f"Loaded {len(df)} rows from csv into {table}")
