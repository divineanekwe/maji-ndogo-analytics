"""
Maji Ndogo Analytics Package

This package provides tools for ingesting, processing, and analyzing
data from the Maji Ndogo agricultural survey.

This __init__.py file exposes the primary data processor classes
and core ingestion functions for easy access.
"""

# Import key functions/classes to the top level of the package
# The '.' means "from the current directory"
from .data_ingestion import create_db_engine, query_data, read_from_web_CSV
from .field_data_processor import FieldDataProcessor
from .weather_data_processor import WeatherDataProcessor
from .hypothesis_test import (
	filter_field_data,
	filter_weather_data,
	run_ttest,
	print_ttest_results,
	hypothesis_results
)

# Define a version for the package
__version__ = '1.0.0'
