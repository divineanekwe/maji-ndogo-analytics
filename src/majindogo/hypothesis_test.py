"""
Hypothesis Testing Module for Maji Ndogo Data

This script contains a set of functions to perform statistical hypothesis
testing (specifically, two-sample t-tests) to compare the means of field
data and weather station data.
"""

from scipy.stats import ttest_ind
import numpy as np
import pandas as pd
import logging

# Get a logger for this module
logger = logging.getLogger("__name__")

def filter_field_data(df, station_id, measurement):
	"""
	Filters the field DataFrame for a specific station and measurement column.
	
	Args:
		df (pd.DataFrame): The main field data DataFrame.
		station_id (int or str): The ID of the weather station to filter by
							(e.g., "Weather_station").
		measurement (str): The name of the measurement column to return
							(e.g., "Temperature", "Rainfall").
	
	Returns:
		pd.Series: A single column (Series) of data matching the criteria.
	"""
	df = df.copy()
	# Use .query() for efficient filtering
	df = df.query("Weather_station == @station_id")
	return df[measurement]

def filter_weather_data(df, station_id, measurement):
	"""
	Filters the weather DataFrame for a specific station and measurement type.
	
	This function filters by "Weather_station_ID" and "Measurement" columns,
	and returns the corresponding 'Value' column.
	
	Args:
		df (pd.DataFrame): The processed weather station DataFrame.
		station_id (int or str): The ID of the weather station to filter by.
		measurement (str): The name of the measurement type to filter by.
	
	Returns:
		pd.Series: A single column ("Value") of data matching the criteria
	"""
	df = df.copy()
	# Use .queryr() for multi-column filtering
	df = df.query("Weather_station_ID == @station_id \
					and Measurement == @measurement")
	return df['Value']

def run_ttest(Column_A, Column_B):
	"""
	Performs an independent two-sample t-test (Welch's t-test).
	
	This test assumes the population variances are unequal (equal_var=False)
	which is a safer and more common assumption.
	
	Args:
		Column_A (pd.Series or np.array): The first sample of data.
		Column_B (pd.Serires or np.array): The second sample of data.
	
	Returns:
		tuple: A tuple containing the t-statistic (float) and the p-value (float).
	"""
	return ttest_ind(Column_A, Column_B, equal_var=False)

def print_ttest_results(station_id, measurement, p_value, alpha):
	"""
	Interprets and prints the results of a t-test based on the p-value.
	
	Compares the p-value to the significance level (alpha) to determine
	whether to reject to the null hypothesis.
	
	Args:
		station_id (int or str): The ID of the station being tested.
		measurement (str): The name of the measurement being tested.
		p_value (float): The calculated p-value from the t-test.
		alpha (float): The significance level (e.g., 0.05) to compare against.
	
	Returns:
		None
	"""
	if p_value < alpha:
		print(f"   Significant difference in {measurement} detected at Station {station_id}, (P-Value: {p_value:.5f} < {alpha}). Null hypothesis rejected.")
	else:
		print(f"   No significant difference in {measurement} detected at Station {station_id}, (P-Value: {p_value:.5f} > {alpha}).Null hypothesis not rejected.")

def hypothesis_results(field_df, weather_df, list_measurements_to_compare, alpha=0.05):
	"""
	Main function to run the complete hypothesis testing pipeline.
	
	Loops over all unique stations and all specified measurements,
	performs a t-test for each combination, and prints the results.
	
	Args:
		field_df (pd.DataFrame): The processed field data DataFrame.
		weather_df (pd.DataFrame): The processed weather data DataFrame.
		list_measurements_to_compare (list): A list of string names of the
												meaurements to test (e.g., ['Temperature']).
		alpha (float, optional): The significance level. Defaults to 0.05
	
	Returns:
		None
	"""
	# Get a sorted unique list of station IDs from the field data
	stations = sorted(field_df["Weather_station"].unique())
	
	for station in stations:
		for measurement in list_measurements_to_compare:
			# Filter both datasets for the specific station and measurement
			field_values = filter_field_data(field_df, station, measurement)
			weather_values = filter_weather_data(weather_df, station, measurement)
			
			# Perform t-test and print the interpreted results
			t_statistic, p_value = run_ttest(field_values, weather_values)
			print_ttest_results(station, measurement, p_value, alpha)
