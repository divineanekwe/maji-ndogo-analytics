"""
Setup script for the maji_ndogo_analytics package.

This script uses setuptools to package the project modules so they can be
installed via pip and used in other projects.
"""

from setuptools import setup, find_packages

setup(
	# --- Package Metadata ---
	# This is the "Distribution Name" (e.g., pip install maji-ndogo-analytics)
	name='maji-ndogo-analytics',
	version='1.0.0',
	description='A Python package for ingesting and processing Maji Ndogo data.',
	long_description=open('README.md').read(),
	long_description_content_type='text/markdown',
	author='Divine Anekwe',
	author_email='divine.anekwe.chukwubuikem@gmail.com',
	url='https://github.com/divineanekwe/maji-ndogo-analytics',
	# -- Build Configuration ---
	# Use package_dir to point to the 'src' directory
	package_dir={'': 'src'},
	# Use find_packages to automatically find the 'majindogo' package
	# This will find the 'majindogo' folder in 'src/'
	packages=find_packages(where='src'),
	# --- Dependencies ---
	# List all libraries your code requires to run
	install_requires=[
		'pandas',
		'numpy',
		'SQLAlchemy',
		'scipy'
	],
	# -- Testing Dependencies ---
	# List libraries required only for running tests
	extra_require={
		'test': [
			'pytest'
		],
	},
	# --- Classifiers (For PyPI) ---
	classifiers=[
		'Programming Language :: Python :: 3',
		'Licence :: OSI Approved :: MIT Licence',
		'Operating System :: OS Independent',
		'Intended Audience :: Developers',
		'Topic :: Scientific/Engineering :: Information Analysis',
	],
	license='MIT',
	python_requires='>=3.8',
)
