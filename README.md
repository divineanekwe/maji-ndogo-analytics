# Maji Ndogo Analytics Package

This package refactors and bundles a series of data processing modules originally
developed during the ALX Data Science program. It's purpose is to provide a clean
installable, and reusable toolkit for analyzing the Maji Ndogo agricultural survey data.

## Features

* **Data Ingestion:** Robust functions for loading data from SQL databases (SQLite)
	and remote CSVs.
* **Field Data Processing:** A class (`FieldDataProcessor`) to clean, rename,
	and merge field data.
* **Weather Data Processing:** A class (`WeatherDataProcessor`) to parse and
	aggregate raw weather station messages.
* **Hypothesis Testing:** A module (`hypothesis_test`) to perform statiscal
	comparisons (t-tests) between datasets.

## Installation

This package can be installed directly from this GitHub repository using `pip`:

```bash
pip install git+https://github.com/divineanekwe/maji-ndogo-analytics.git
```

## How to Update

To get the latest version, run the `install` command again with the `--upgrade` flag:

```bash
pip install --upgrade git+https://github.com/divineanekwe/maji-ndogo-analytics.git
```

## Usage

Once installed, you can import the processor classes directly into your Python scripts or Jupyter
Notebooks using the PEP 8 compliant name `majindogo`:

```python
from majindogo import FieldDataProcessor, hypothesis_results

print("Package imported successfully!")

# You can now use your classes and functions from anywhere
# config = { ... }
# processor = FieldDataProcessor(config)
# df = processor.process()
```

## Local Development & Testing

If you want to contribute to this package, clone the repository and install it in "editable" mode
with its testing dependencies:

```bash
git clone https://github.com/divineanekwe/maji-ndogo-analytics.git
cd maji-ndogo-analytics
pip install -e ".[test]"
```

You can then run the test suite using pytest:
```bash
pytest
```
