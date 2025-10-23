"""
Pytest script for validating the data processing pipeline outputs.

This script reads the temporary CSV files created by the main notebook 
and performs various checks to ensure data integrity and correctness 
after processing by FieldDataProcessor and WeatherDataProcessor.
"""

import pandas as pd
import numpy as np
import pytest # Make sure pytest is installed (`pip install pytest`)
import os

# --- Fixtures to load data ---
# Pytest fixtures are special functions that set up data or resources needed by tests.
# They run once before the tests that use them.

@pytest.fixture(scope='module')
def weather_df():
    """Loads the sampled weather DataFrame from CSV."""
    if not os.path.exists('sampled_weather_df.csv'):
        pytest.fail("sampled_weather_df.csv not found. Please run the main notebook cell first.")
    return pd.read_csv('sampled_weather_df.csv')

@pytest.fixture(scope='module')
def field_df():
    """Loads the sampled field DataFrame from CSV."""
    if not os.path.exists('sampled_field_df.csv'):
        pytest.fail("sampled_field_df.csv not found. Please run the main notebook cell first.")
    # We know field_df needs specific dtypes after processing, let's try reading with them
    try:
         # Assuming 'Elevation' and numeric columns are floats after processing
         # Adjust dtypes based on the expected output of your processor
        return pd.read_csv('sampled_field_df.csv') 
    except Exception as e:
        pytest.fail(f"Failed to read sampled_field_df.csv. Error: {e}")

# --- Test Functions ---
# Each function starting with 'test_' is automatically discovered by pytest.

def test_read_weather_DataFrame_shape(weather_df):
    """Test if the weather DataFrame has the expected shape."""
    assert weather_df.shape is not None, "Weather DataFrame failed to load."
    # Add more specific shape checks if known, e.g., assert weather_df.shape == (expected_rows, expected_cols)
    assert weather_df.shape[1] > 0, "Weather DataFrame has no columns." # Basic check

def test_read_field_DataFrame_shape(field_df):
    """Test if the field DataFrame has the expected shape."""
    assert field_df.shape is not None, "Field DataFrame failed to load."
    # Add more specific shape checks based on expected output after merges/processing
    assert field_df.shape[1] > 10, "Field DataFrame seems too narrow, check processing steps." # Example check

def test_weather_DataFrame_columns(weather_df):
    """Test if the weather DataFrame contains essential columns."""
    expected_cols = ['Weather_station_ID', 'Message', 'Measurement', 'Value'] # Adjust based on actual expected columns
    assert all(col in weather_df.columns for col in expected_cols), \
        f"Weather DataFrame missing one or more expected columns: {expected_cols}"

def test_field_DataFrame_columns(field_df):
    """Test if the field DataFrame contains essential columns after processing."""
    # This checks if the column renaming and merging likely happened
    # --- FIX: Changed 'Weather_station_ID' to 'Weather_station' to match the actual merged data ---
    expected_cols = ['Field_ID', 'Elevation', 'Latitude', 'Longitude', 'Location', 'Slope', 'Rainfall', 
                        'Min_temperature_C', 'Max_temperature_C', 'Ave_temps', 'Soil_fertility', 'Soil_type', 
                        'pH', 'Pollution_level', 'Plot_size', 'Annual_yield', 'Crop_type', 'Standard_yield', 
                        'Weather_station'
                    ]

    assert all(col in field_df.columns for col in expected_cols), \
        f"Field DataFrame missing one or more expected columns: {expected_cols}"
    assert 'Annual_yield' in field_df.columns and 'Crop_type' in field_df.columns, "Column swap likely failed."

def test_field_DataFrame_non_negative_elevation(field_df):
    """Test if the 'Elevation' column contains only non-negative values."""
    assert 'Elevation' in field_df.columns, "Elevation column not found."
    # Check if minimum elevation is >= 0, ignoring NaNs
    min_elevation = field_df['Elevation'].min()
    assert min_elevation >= 0, f"Elevation contains negative values: {min_elevation}"

def test_crop_types_are_valid(field_df):
    """Test if the 'Crop_type' column contains only expected crop types after cleaning."""
    assert 'Crop_type' in field_df.columns, "Crop_type column not found."
    # Define the set of expected crop types (adjust based on your data)
    valid_crop_types = {'cassava', 'wheat', 'tea', 'maize', 'potato', 'rice', 'banana', 'coffee'} 
    
    # Get unique crop types from the DataFrame, handling potential NaNs
    actual_crop_types = set(field_df['Crop_type'].dropna().unique())
    
    # Check if all actual types are within the valid set
    invalid_types = actual_crop_types - valid_crop_types
    assert not invalid_types, f"Invalid crop types found after cleaning: {invalid_types}"

def test_positive_rainfall_values(field_df):
    """Test if the 'Rainfall' column contains only non-negative values."""
    # This assumes 'Rainfall' column exists after merge/processing
    if 'Rainfall' in field_df.columns:
         # Check if minimum rainfall is >= 0, ignoring NaNs
        min_rainfall = field_df['Rainfall'].min()
        assert min_rainfall >= 0, f"Rainfall contains negative values: {min_rainfall}"
    else:
        pytest.skip("Rainfall column not found, skipping test.") # Skip if column missing

