"""
Data Ingestion Module

This module contains functions responsible for connecting to and querying data from
external sources, such as local SQLite databases and remote CSV files. It includes
robust error handling and logging for system diagnostic purposes.
"""

from sqlalchemy import create_engine, text
import logging
import pandas as pd

# Name our logger so we know that logs from this module come from the data_ingestion module
# We GET the logger, but we DO NOT configure it here.
logger = logging.getLogger(__name__)

def create_db_engine(db_path):
    """
    Creates an SQLAlchemy engine and tests the connection to the database.

    Args:
        db_path (str): The connection string or path to the SQLite database file.
    
    Returns:
        sqlalchemy.engine.base.Engine: The active database engine object.
    
    Raises:
        ImportError: If the SQLAlchemy package is not installed.
        Exception: If the engine fails to connect or create the database file.
    """
    try:
        engine = create_engine(db_path)
        # Test connection
        with engine.connect() as conn:
            pass
        # test if the database engine was created successfully
        logger.info("Database engine created successfully.")
        return engine # Return the engine object if it all works well
    except ImportError: #If we get an ImportError, inform the user SQLAlchemy is not installed
        logger.error("SQLAlchemy is required to use this function. Please install it first.")
        raise e
    except Exception as e:# If we fail to create an engine inform the user
        logger.error(f"Failed to create database engine. Error: {e}")
        raise e
    
def query_data(engine, sql_query):
    """
    Executes an SQL query on the provided engine and loads the result into a Pandas DataFrame.

    Args:
        engine (sqlalchemy.engine.base.Engine): The active database engine object.
        sql_query (str): The SQL query string to be executed.
    
    Returns:
        pd.DataFrame: The DataFrame containing the query results.

    Raises:
        ValueError: If the executed SQL query returns an empty DataFrame.
        Exception: If any other database or connection error occurs during the query.
    """
    try:
        with engine.connect() as connection:
            df = pd.read_sql_query(text(sql_query), connection)
        if df.empty:
            # Log a message or handle the empty DataFrame scenario as needed
            msg = "The query returned an empty DataFrame."
            logger.error(msg)
            raise ValueError(msg)
        logger.info("Query executed successfully.")
        return df
    except ValueError as e: 
        logger.error(f"SQL query failed. Error: {e}")
        raise e
    except Exception as e:
        logger.error(f"An error occurred while querying the database. Error: {e}")
        raise e
    
def read_from_web_CSV(URL):
    """
    Reads a CSV file directly from a web URL into a Pandas DataFrame.

    Args:
        URL (str): The public web URL pointing to the CSV file.

    Returns:
        pd.DataFrame: The DataFrame containing the CSV data.

    Raises:
        pd.errors.EmptyDataError: If the URL points to a file with no data.
        Exception: If the URL is unreachable or reading the CSV fails for other reasons.
    """
    try:
        df = pd.read_csv(URL)
        logger.info("CSV file read successfully from the web.")
        return df
    except pd.errors.EmptyDataError as e:
        logger.error("The URL does not point to a valid CSV file. Please check the URL and try again.")
        raise e
    except Exception as e:
        logger.error(f"Failed to read CSV from the web. Error: {e}")
        raise e
