# Lab Experiment Analyzer

A comprehensive Python library for analyzing laboratory experiment data from earth science, atmospheric science, and chemistry labs.

## Features

- **Data Loading**: Load CSV and Excel files with unit and metadata handling
- **Descriptive Statistics**: Calculate mean, std dev, CV, confidence intervals, and more
- **Outlier Detection**: Multiple methods (Z-score, Modified Z-score, IQR, Grubbs' test, Dixon's Q)
- **Error Analysis**: Standard error, error propagation, uncertainty calculations
- **Rich Visualizations**: Distribution plots, scatter plots, box plots, Q-Q plots, and more
- **Sample Data Generators**: Built-in functions to generate realistic lab data for testing

## Installation

### Install from source

```bash
# Clone the repository
cd lab_experiment_analyzer

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

### Dependencies

- pandas >= 2.0.0
- numpy >= 1.24.0
- scipy >= 1.10.0
- statsmodels >= 0.14.0
- scikit-learn >= 1.3.0
- matplotlib >= 3.7.0
- seaborn >= 0.12.0
- openpyxl >= 3.1.0

## Quick Start

```python
from lab_analyzer import LabData, Statistics, OutlierDetector, ErrorAnalyzer, LabVisualizer
from lab_analyzer.utils import generate_sample_soil_data

# Generate sample data
data = generate_sample_soil_data(n_samples=30)

# Calculate statistics
stats = Statistics(data)
ph_stats = stats.describe('pH')
print(f"pH: {ph_stats['mean']:.2f} ± {ph_stats['std']:.2f}")

# Detect outliers
detector = OutlierDetector(data)
outliers = detector.zscore('pH', threshold=3.0)
print(f"Found {outliers.sum()} outliers")

# Error analysis
error_analyzer = ErrorAnalyzer(data)
mean, lower, upper = error_analyzer.confidence_interval('pH', confidence=0.95)
print(f"95% CI: [{lower:.2f}, {upper:.2f}]")

# Visualize
viz = LabVisualizer()
viz.plot_distribution(data['pH'], outliers=outliers)
viz.show_all()
```

## Usage Guide

### 1. Loading Data

```python
from lab_analyzer import LabData

# Load CSV file
data = LabData.load('soil_samples.csv')

# Load Excel file with units row
data = LabData.load('lab_data.xlsx', units_row=1)

# Create from dictionary
data = LabData.create_from_dict({
    'pH': [7.2, 7.4, 7.1, 7.3],
    'temperature': [25.0, 25.5, 24.8, 25.2]
}, units={'temperature': '°C'})

# Create from replicates
data = LabData.create_replicates(
    values=[7.2, 7.4, 7.1, 7.3, 7.2],
    measurement_name='pH',
    conditions={'location': 'Site A', 'temperature': 25}
)
```

### 2. Descriptive Statistics

```python
from lab_analyzer import Statistics

stats = Statistics(data)

# Single column statistics
ph_stats = stats.describe('pH')
print(f"Mean: {ph_stats['mean']:.2f}")
print(f"Std Dev: {ph_stats['std']:.2f}")
print(f"CV: {ph_stats['cv']:.1f}%")

# Summary table for multiple columns
summary = stats.summary_table(['pH', 'temperature', 'salinity'])
print(summary)

# Grouped statistics
grouped = stats.grouped_statistics('pH', 'location', 'mean')

# Correlation matrix
corr = stats.correlation_matrix(['pH', 'temperature', 'moisture'])

# Normality test
normality = stats.normality_test('pH', test='shapiro')
if normality['p_value'] > 0.05:
    print("Data appears normally distributed")
```

### 3. Outlier Detection

```python
from lab_analyzer import OutlierDetector

detector = OutlierDetector(data)

# Z-score method (standard: |z| > 3)
outliers_z = detector.zscore('pH', threshold=3.0)

# Modified Z-score (MAD-based, more robust)
outliers_mad = detector.modified_zscore('pH', threshold=3.5)

# IQR method
outliers_iqr = detector.iqr_method('pH', multiplier=1.5)

# Grubbs' test (for single outliers)
is_outlier, results = detector.grubbs_test('pH', alpha=0.05)

# Dixon's Q test (for small samples, n=3-30)
is_outlier, results = detector.dixon_q_test('conductivity')

# Consensus outliers (multiple methods must agree)
consensus = detector.consensus_outliers('pH', min_methods=2)

# Get outlier values
outlier_data = detector.get_outlier_values('pH', method='zscore')
print(outlier_data)

# Remove outliers
clean_data = detector.remove_outliers('pH', method='zscore', threshold=3.0)
```

### 4. Error Analysis

```python
from lab_analyzer import ErrorAnalyzer

error_analyzer = ErrorAnalyzer(data)

# Standard error of the mean
sem = error_analyzer.standard_error('pH')
print(f"SEM: ±{sem:.3f}")

# Confidence interval
mean, lower, upper = error_analyzer.confidence_interval('pH', confidence=0.95)
print(f"95% CI: {mean:.2f} [{lower:.2f}, {upper:.2f}]")

# Relative and percent error
rel_error = error_analyzer.relative_error(measured=7.3, true_value=7.0)
pct_error = error_analyzer.percent_error(measured=7.3, true_value=7.0)

# Error propagation - Addition
result, uncertainty = error_analyzer.propagate_addition(
    values=[10.5, 5.2],
    uncertainties=[0.1, 0.2]
)
print(f"Result: {result:.2f} ± {uncertainty:.2f}")

# Error propagation - Multiplication
result, uncertainty = error_analyzer.propagate_multiplication(
    values=[10.0, 5.0],
    uncertainties=[0.1, 0.2]
)

# Error propagation - Power
result, uncertainty = error_analyzer.propagate_power(
    value=10.0,
    uncertainty=0.1,
    power=2
)

# Measurement precision
precision = error_analyzer.measurement_precision('pH')
print(f"CV: {precision['cv']:.1f}%")

# Comprehensive error summary
summary = error_analyzer.error_summary('pH', confidence=0.95)
print(summary['formatted'])  # e.g., "7.23 ± 0.05"
```

### 5. Visualization

```python
from lab_analyzer import LabVisualizer

viz = LabVisualizer()

# Distribution plot with outliers highlighted
viz.plot_distribution(
    data['pH'],
    outliers=outliers,
    title='pH Distribution',
    bins=30
)

# Box plot
viz.plot_boxplot(data, column='pH', group_by='location')

# Scatter plot with error bars and regression
viz.plot_scatter_with_error(
    x=data['concentration'],
    y=data['absorbance'],
    yerr=data['abs_error'],
    regression=True,
    title='Calibration Curve'
)

# Time series
viz.plot_time_series(
    data,
    time_column='date',
    value_columns=['temperature', 'pressure'],
    title='Environmental Measurements'
)

# Comparison bar chart with error bars
viz.plot_comparison_bars(
    data,
    groups='location',
    measure='pH',
    title='pH Comparison by Location'
)

# Q-Q plot (check normality)
viz.plot_qq(data['pH'], title='Normality Check')

# Violin plot
viz.plot_violin(data, column='pH', group_by='location')

# Correlation heatmap
viz.plot_correlation_heatmap(
    data,
    columns=['pH', 'temperature', 'salinity', 'oxygen']
)

# Save all figures
viz.save_all_figures(directory='plots', prefix='lab', format='png', dpi=300)

# Show all plots
viz.show_all()
```

### 6. Utility Functions

```python
from lab_analyzer.utils import *

# Generate sample data
soil_data = generate_sample_soil_data(n_samples=30)
weather_data = generate_sample_weather_data(n_days=365)
titration_data = generate_sample_titration_data(n_trials=5)

# Scientific notation
print(format_scientific(0.000123, precision=3))  # "123 μ"
print(format_scientific(1500000, precision=2))   # "1.5 M"

# Dilution calculation
final_conc = calculate_dilution(
    concentration_initial=0.5,
    volume_initial=10,
    volume_final=50
)

# Molarity calculation
molarity = calculate_molarity(
    mass_g=5.85,
    molecular_weight_g_mol=58.5,
    volume_L=0.1
)

# Significant figures
rounded = round_to_sig_figs(0.012345, sig_figs=3)  # 0.0123

# Temperature conversion
fahrenheit = convert_temperature(25, 'C', 'F')  # 77.0

# Validate measurements
is_valid = validate_ph(7.2)  # True

# Print formatted summary
print_summary_table(data, title="Soil Analysis Summary")
```

## Complete Example

See `examples/soil_analysis_example.py` for a comprehensive demonstration:

```bash
cd examples
python soil_analysis_example.py
```

This example demonstrates:
- Loading/generating sample soil data
- Calculating comprehensive statistics
- Detecting outliers with multiple methods
- Performing error analysis and uncertainty propagation
- Creating 6 different types of visualizations
- Testing for normality
- Exporting results to CSV and images

## Project Structure

```
lab_experiment_analyzer/
├── lab_analyzer/                 # Main package
│   ├── __init__.py
│   ├── data_loader.py           # Load CSV/Excel data
│   ├── statistics.py            # Descriptive statistics
│   ├── outlier_detector.py      # Outlier detection methods
│   ├── error_analyzer.py        # Error analysis & propagation
│   ├── visualizer.py            # Publication-ready plots
│   ├── utils.py                 # Helper functions
│   ├── hypothesis_tester.py     # (Placeholder for future)
│   ├── regression.py            # (Placeholder for future)
│   └── report_generator.py      # (Placeholder for future)
├── examples/
│   └── soil_analysis_example.py # Complete workflow example
├── tests/                        # Unit tests
├── requirements.txt              # Dependencies
├── setup.py                      # Package installation
└── README.md                     # This file
```

## API Reference

### LabData
- `load(file_path, ...)` - Load CSV/Excel files
- `create_from_dict(data_dict, units)` - Create from dictionary
- `create_replicates(values, ...)` - Create replicate dataset
- `get_numeric_columns()` - Get numeric column names
- `get_column_info(column)` - Get column statistics

### Statistics
- `describe(column)` - Comprehensive descriptive statistics
- `summary_table(columns)` - Multi-column summary table
- `grouped_statistics(measure, group_by)` - Group-wise statistics
- `coefficient_of_variation(column)` - Calculate CV
- `confidence_interval(column, confidence)` - CI for mean
- `correlation_matrix(columns)` - Correlation matrix
- `normality_test(column, test)` - Test for normal distribution

### OutlierDetector
- `zscore(column, threshold)` - Z-score method
- `modified_zscore(column, threshold)` - MAD-based Z-score
- `iqr_method(column, multiplier)` - IQR method
- `grubbs_test(column, alpha)` - Grubbs' test
- `dixon_q_test(column, alpha)` - Dixon's Q test
- `detect_all_methods(column)` - Run all methods
- `consensus_outliers(column, min_methods)` - Consensus detection
- `get_outlier_values(column, method)` - Get outlier data points
- `remove_outliers(column, method)` - Return cleaned data

### ErrorAnalyzer
- `standard_error(column)` - Standard error of mean
- `confidence_interval(column, confidence)` - Confidence interval
- `relative_error(measured, true_value)` - Relative error
- `percent_error(measured, true_value)` - Percent error
- `propagate_addition(values, uncertainties)` - Error propagation (add/subtract)
- `propagate_multiplication(values, uncertainties)` - Error propagation (multiply/divide)
- `propagate_power(value, uncertainty, power)` - Error propagation (power)
- `measurement_precision(column)` - Precision analysis
- `error_summary(column)` - Comprehensive error report

### LabVisualizer
- `plot_distribution(data, outliers, ...)` - Histogram with KDE
- `plot_boxplot(data, column, group_by)` - Box plot
- `plot_scatter_with_error(x, y, xerr, yerr)` - Scatter with error bars
- `plot_time_series(data, time_column, value_columns)` - Time series plot
- `plot_comparison_bars(data, groups, measure)` - Comparison bar chart
- `plot_qq(data)` - Q-Q plot for normality
- `plot_violin(data, column, group_by)` - Violin plot
- `plot_correlation_heatmap(data, columns)` - Correlation heatmap
- `save_all_figures(directory, prefix, format, dpi)` - Save all plots
- `show_all()` - Display all plots

## Use Cases

### Earth Science
- Soil chemistry analysis (pH, nutrients, moisture)
- Rock and mineral composition
- Groundwater quality testing
- Sediment analysis

### Atmospheric Science
- Weather station data (temperature, pressure, humidity)
- Air quality measurements (CO₂, PM2.5, ozone)
- Atmospheric sampling
- Climate monitoring

### Chemistry Labs
- Titration experiments
- Calibration curves
- Replicate measurements
- Quality control testing

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License.

## Citation

If you use this software in your research, please cite:

```
Lab Experiment Analyzer (2024)
https://github.com/yourusername/lab-experiment-analyzer
```

## Support

For issues or questions, please visit the GitHub repository.
