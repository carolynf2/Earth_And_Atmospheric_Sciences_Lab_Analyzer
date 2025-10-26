"""
Lab Experiment Analyzer
========================

A comprehensive Python library for analyzing laboratory experiment data
from earth science, atmospheric science, and chemistry labs.

Features:
- Load and validate experimental data (CSV/Excel)
- Calculate descriptive statistics with error margins
- Detect outliers using multiple methods (Z-score, IQR, Grubbs)
- Error propagation and uncertainty analysis
- Hypothesis testing (T-tests, ANOVA, Chi-square)
- Linear and polynomial regression with diagnostics
- Professional visualizations for lab reports
- Generate summary tables and export reports

Typical Workflow:
    >>> from lab_analyzer import LabData, Statistics, OutlierDetector
    >>>
    >>> # Load data
    >>> data = LabData.load('measurements.csv')
    >>>
    >>> # Analyze
    >>> stats = Statistics(data)
    >>> summary = stats.describe('pH')
    >>>
    >>> # Detect outliers
    >>> detector = OutlierDetector(data)
    >>> outliers = detector.zscore('pH', threshold=3.0)
    >>>
    >>> # Visualize
    >>> from lab_analyzer import Visualizer
    >>> viz = Visualizer()
    >>> viz.plot_distribution(data['pH'], outliers=outliers)
"""

__version__ = "1.0.0"
__author__ = "Lab Analysis Team"

from .data_loader import LabData
from .statistics import Statistics
from .outlier_detector import OutlierDetector
from .error_analyzer import ErrorAnalyzer
from .hypothesis_tester import HypothesisTester
from .regression import RegressionAnalyzer
from .visualizer import LabVisualizer
from .report_generator import ReportGenerator

__all__ = [
    'LabData',
    'Statistics',
    'OutlierDetector',
    'ErrorAnalyzer',
    'HypothesisTester',
    'RegressionAnalyzer',
    'LabVisualizer',
    'ReportGenerator'
]
