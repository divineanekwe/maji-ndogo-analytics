"""
Field Data Processor Module

This module contains the FieldDataProcessor class, designed to ingest, clean, and integrate
field survey data from various sources (local SQL database and web CSV files). It manages
database connections, performs essential data transformations, and implements structured
logging for traceablity
"""
import pandas as pd
import logging
from sqlalchemy import text  # Import necessary for query_data usage

# Use a relative import to find the sibling module 'data_ingestion'
from .data_ingestion import create_db_engine, query_data, read_from_web_CSV

class FieldDataProcessor:
	"""
	Manages the ingestion, cleaning, and transformation pipeline for
	Maji Ndogo field survey data.
	
	This class encapsulates all the steps required to take raw SQL data,
	apply corrections, rename columns, and merge external weather data.
	
	Attributes:
		db_path (str): The connection string for the SQL database.
		sql_query (str): The SQL query to execute for data ingestion.
		columns_to_rename (dict): Map for swapping column names.
		values_to_rename (dict): Map for correcting misspelled crop types.
		weather_map_data (str): URL for the weather station mapping CSV.
		df (pd.DataFrame): The main DataFrame, populated after processing.
		engine (sqlalchemy.engine.base.Engine): The SQLAlchemy engine instance.
		logger (logging.Logger): The logger instance for this class.
	"""
	
	def __init__(self, config_params, logging_level="INFO"):
		"""
		Initializes the FieldDataProcessor with configuration parameters and sets up logging.
		
		Args:
			config_params (dict): A dictionary containing configuration settings, including
									database path, SQL query, column renaming map,
								  	value renaming map, and weather mapping URL.
			logging_level (str, optional): The minimum severity level for logging
											("DEBUG", "INFO", "WARNING", "NONE"). Defaults to "INFO".
		"""		
		# Initialising class with attributes we need.
		self.db_path = config_params["db_path"]
		self.sql_query = config_params["sql_query"]
		self.columns_to_rename = config_params["columns_to_rename"]
		self.values_to_rename = config_params["values_to_rename"]
		self.weather_map_data = config_params["weather_mapping_csv"]
		
		self.initialize_logging(logging_level)
		
		# We create empty objects to store the DataFrame and engine in
		self.df = None
		self.engine = None
	
	# This method enables logging in the class
	def initialize_logging(self, logging_level):
		"""
		Sets up a unique logger instance for this object.
		
		This method configures the logger"s name, propagation, level, and handlers.
		
		Args:
			logging_level (str): The minimum severity level for logging.
		"""
		logger_name = __name__ + ".FieldDataProcessor"
		self.logger = logging.getLogger(logger_name)
		self.logger.propagate = False # Prevents log messages from being propagated to the root logger
		
		# Set logging level
		if logging_level.upper() == "DEBUG":
			log_level = logging.DEBUG
		elif logging_level.upper() == "INFO":
			log_level = logging.INFO
		elif logging_level.upper() == "NONE":  # Option to disable logging
			self.logger.disabled = True
			return
		else:
			log_level = logging.INFO
		
		self.logger.setLevel(log_level)
		
		# Only add handler if not already added to avoid duplicate messages
		if not self.logger.handlers:
			ch = logging.StreamHandler()  # Create console handler
			formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
			ch.setFormatter(formatter)
			self.logger.addHandler(ch)
		
		# Use self.logger.info(), self.logger.debug(), etc.
	
	# DataFrame methods
	def ingest_sql_data(self):
		"""
		Creates the database engine and loads the agricultural data into self.df
		
		Returns:
			pd.DataFrame: The DataFrame containing the merged SQL query results.
		
		Raises:
			Exception: If the database connection or query execution fails.
		"""
		self.engine = create_db_engine(self.db_path)
		self.df = query_data(self.engine, self.sql_query)
		self.logger.info("Successfully loaded data.")
		return self.df
	
	def rename_columns(self):
		"""
		Performs a two-way swap of the "Annual_yield" and "Crop_type" columns
		using a temporary placeholder name.
		"""
		# Extract the columns to rename from the configuration
		column1, column2 = list(self.columns_to_rename.keys())[0], list(self.columns_to_rename.values())[0]
		
		# Temporarily rename of one of the columns to avoid a naming conflict
		temp_name = "__temp_name_for_swap__"
		self.df = self.df.rename(columns = {column1: temp_name, column2: column1})
		
		while temp_name in self.df.columns:
			# Perform the swap
			self.df = self.df.rename(columns = {temp_name: column2})
			temp_name += "_"
		
		self.logger.info(f"Swapped columns: {column1} with {column2}")
	
	def apply_corrections(self, column_name="Crop_type", abs_column="Elevation"):
		"""
		Applies data cleaning steps:
		1. Takes the absolute value of the specified column (e.g. "Elevation").
		2. Corrects misspellings in the "Crop_type" column using the values_to_rename map.
		
		Args:
			column_name (str): The name of the column to correct (e.g., "Crop_type").
			abs_column (str): The name of the column to apply absolute value to.
		"""
		self.df[abs_column] = self.df[abs_column].abs()
		# Apply corrections: strip whitespace, then use.get() for lookup/fallback
		self.df[column_name] = self.df[column_name].apply(
			lambda crop: self.values_to_rename.get(crop.strip(), crop.strip())
		)
	
	def weather_station_mapping(self):
		"""
		Reads the weather station mapping data from the web and merges it
		into the main DataFrame on the "Field_ID" column.
		
		Returns:
			pd.DataFrame: The DataFrame after the successful merge.
		"""
		weather_map_df = read_from_web_CSV(self.weather_map_data)
		weather_map_df = weather_map_df.drop(columns = "Unnamed: 0", errors = "ignore")
		self.df = self.df.merge(weather_map_df, on = "Field_ID", how = "left")
		return self.df
	
	def process(self):
		"""
		Executes the full data processing pipeline in the correct sequence:
		1. Ingests SQL data.
		2. Renames Annual_yield and Crop_type columns.
		3. Applies string correction and absolute value.
		4. Merges external weather station data.
		"""
		self.ingest_sql_data()
		self.rename_columns()
		self.apply_corrections()
		self.weather_station_mapping()
