"""
Weather Data Processor Module

This module contains the WeatherDataProcessor class, designed to ingest web-based
weather data, extract specific measurements (Temperature, Rainfall, Pollution)
using regular expressions, and calculate summary statistics per weather station.
"""
import re
import numpy as np
import pandas as pd
import logging

# Use a relative import to find the sibling module 'data_ingestion'
from .data_ingestion import read_from_web_CSV

class WeatherDataProcessor:
	"""
	A class to process weather station data.
	
	This class encapsulates all the steps needed to load, clean,
	and transform raw weather message data into an analyzable format.
	
	Attributes:
		weather_station_data (str): URL path to the weather station CSV.
		patterns (dict): Dictionary of regex patterns for measurement extraction.
		weather_df (pd.DataFrame): The DataFrame holding the processed weather data.
		logger (logging.Logger): The loggger instance for this class.
	"""
	
	def __init__(self, config_params, logging_level="INFO"): 
		"""
		Initializes the WeatherDataProcessor with configuration parameters and sets up logging.
		
		Args:
			config_params (dict): A dictionary containing the path to the weather data CSV
									and the regex pattern for measurement extraction.
			logging_level (str, optional): The minimum severity level for logging
											("DEBUG", "INFO", "WARNING", "NONE"). Defaults to "INFO".
		"""
		self.weather_station_data = config_params["weather_csv_path"]
		self.patterns = config_params["regex_patterns"]
		self.weather_df = None
		self.initialize_logging(logging_level)
	
	def initialize_logging(self, logging_level):
		"""
		Sets up a unique logger instance for this object.
		
		This method configures the logger"s name, propagation, level, and handlers.
		
		Args:
			logging_level (str): The minimum severity level for logging.
		"""
		logger_name = __name__ + ".WeatherDataProcessor"
		self.logger = logging.getLogger(logger_name)
		self.logger.propagate = False
		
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
		
		# Only add handler if not alread added to avoid duplicate messages
		if not self.logger.handlers:
			ch = logging.StreamHandler()  # Create console handler
			formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
			ch.setFormatter(formatter)
			self.logger.addHandler(ch)
	
	def weather_station_mapping(self):
		"""
		Reads the weather station data from the web and stores it in self.weather_df.
		
		Here, you can apply any initial transformations to self.weather_df if necessary.
		"""
		self.weather_df = read_from_web_CSV(self.weather_station_data)
		self.logger.info("Successfully loaded weather station data from the web.")
	
	def extract_measurement(self, message):
		"""
		Extracts a measurement type (key) and its corresponding numeric value from a messasge
		string using defined regex patterns.
		
		Args:
			message (str): The message string containing measurement information.
		
		Returns:
			tuple: A tuple containing (measurement_key: str, value: float), or (None, None)
					if no match is found.
		"""
		for key, pattern in self.patterns.items():
			match = re.search(pattern, message)
			if match:
				self.logger.debug(f"Measurement extracted: {key}")
				return key, float(next((x for x in match.groups() if x is not None)))
		
		self.logger.debug("No measurement match found.")
		return None, None
	
	def process_messages(self):
		"""
		Applies the extract_measurement method to the "Message" column to split the
		extracted measurement type and value into two new separate columns.
		
		Returns:
			pd.DataFrame: The DataFrame with "Measurement" and "Value" columns added.
		"""
		if self.weather_df is not None:
			# Apply extracttion function and get a Series of tuples
			result = self.weather_df["Message"].apply(self.extract_measurement)
			
			# Unpaack the Series of tuplies into two separate columns (Measurement and Value)
			self.weather_df["Measurement"], self.weather_df["Value"] = zip(*result)
			
			self.logger.info("Messages processed and measurements extracted.")
		else:
			self.logger.warning("weather_df is not initialized, skipping message processing.")
		
		return self.weather_df
	
	def calculate_means(self):
		"""
		Calculates the mean "Value" for each unique combination of "Weather_station_ID"
		and "Measurement", and unstacks the result for a wide table format.
		
		Returns:
			pd.DataFrame: A DataFrame with Weather_Station_ID as the index and
							Measurements as columns (unstacked).
		"""
		if self.weather_df is not None:
			# Group by station and measurement type, then calculate the mean
			means = self.weather_df.groupby(by = ["Weather_station_ID", "Measurement"])["Value"].mean()
			self.logger.info("Mean values calcualted.")
			# Unstack the "Measurement" index level to become new columns
			return means.unstack()
		else:
			self.logger.warning("weather_df is not initialized, cannot calculate means.")
			return None
	
	def process(self):
		"""
		Executes the full weather data processing pipeline sequentially:
		1. Loads the data.
		2. Extracts measurements and values.
		3. Calculates and returns the mean values per station.
		"""
		self.weather_station_mapping()  # Load and assign data to weather_df
		self.process_messages()  # Process messages to extract measurements
		self.logger.info("Data processing completed.")
