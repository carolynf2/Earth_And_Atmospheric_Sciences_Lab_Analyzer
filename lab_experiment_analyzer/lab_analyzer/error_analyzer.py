"""
Error Analyzer Module
======================

Calculate error margins, propagate uncertainty, and analyze measurement precision.
"""

import pandas as pd
import numpy as np
from typing import Optional, Union, List, Tuple, Dict
from scipy import stats as scipy_stats
import warnings


class ErrorAnalyzer:
    """
    Analyze measurement errors and uncertainty.

    Provides standard error, confidence intervals, error propagation,
    and precision analysis for laboratory measurements.
    """

    def __init__(self, data: pd.DataFrame):
        """
        Initialize the ErrorAnalyzer.

        Parameters
        ----------
        data : pd.DataFrame
            Laboratory data to analyze
        """
        self.data = data

    def standard_error(
        self,
        column: str,
        population: bool = False
    ) -> float:
        """
        Calculate standard error of the mean (SEM).

        SEM = σ / √n

        Parameters
        ----------
        column : str
            Column name
        population : bool, default=False
            Use population std (ddof=0) vs sample std (ddof=1)

        Returns
        -------
        float
            Standard error of the mean

        Examples
        --------
        >>> analyzer = ErrorAnalyzer(data)
        >>> sem = analyzer.standard_error('pH')
        >>> mean = data['pH'].mean()
        >>> print(f"pH = {mean:.2f} ± {sem:.2f}")
        """
        if column not in self.data.columns:
            raise ValueError(f"Column '{column}' not found")

        series = self.data[column].dropna()
        ddof = 0 if population else 1

        return scipy_stats.sem(series, ddof=ddof)

    def confidence_interval(
        self,
        column: str,
        confidence: float = 0.95
    ) -> Tuple[float, float, float]:
        """
        Calculate confidence interval for the mean.

        Parameters
        ----------
        column : str
            Column name
        confidence : float, default=0.95
            Confidence level (0.0 to 1.0)

        Returns
        -------
        tuple
            (mean, lower_bound, upper_bound)

        Examples
        --------
        >>> mean, lower, upper = analyzer.confidence_interval('temperature', 0.95)
        >>> print(f"95% CI: {mean:.2f} [{lower:.2f}, {upper:.2f}]")
        """
        series = self.data[column].dropna()

        mean = series.mean()
        sem = scipy_stats.sem(series)
        n = len(series)
        df = n - 1

        # T-distribution critical value
        t_crit = scipy_stats.t.ppf((1 + confidence) / 2, df)
        margin = t_crit * sem

        return (mean, mean - margin, mean + margin)

    def relative_error(
        self,
        measured: Union[float, pd.Series],
        true_value: float,
        percent: bool = False
    ) -> Union[float, pd.Series]:
        """
        Calculate relative error.

        Relative Error = (Measured - True) / True

        Parameters
        ----------
        measured : float or pd.Series
            Measured value(s)
        true_value : float
            True/accepted value
        percent : bool, default=False
            Return as percentage

        Returns
        -------
        float or pd.Series
            Relative error

        Examples
        --------
        >>> # Single measurement
        >>> rel_error = analyzer.relative_error(7.3, true_value=7.0)
        >>>
        >>> # Multiple measurements
        >>> rel_errors = analyzer.relative_error(data['pH'], true_value=7.0, percent=True)
        """
        if true_value == 0:
            raise ValueError("True value cannot be zero for relative error")

        rel_err = (measured - true_value) / true_value

        return rel_err * 100 if percent else rel_err

    def percent_error(
        self,
        measured: Union[float, pd.Series],
        true_value: float
    ) -> Union[float, pd.Series]:
        """
        Calculate percent error.

        % Error = |(Measured - True) / True| × 100%

        Parameters
        ----------
        measured : float or pd.Series
            Measured value(s)
        true_value : float
            True/accepted value

        Returns
        -------
        float or pd.Series
            Percent error

        Examples
        --------
        >>> pct_err = analyzer.percent_error(7.3, true_value=7.0)
        >>> print(f"Percent error: {pct_err:.1f}%")
        """
        return np.abs(self.relative_error(measured, true_value, percent=True))

    def propagate_addition(
        self,
        values: List[float],
        uncertainties: List[float]
    ) -> Tuple[float, float]:
        """
        Propagate uncertainty through addition/subtraction.

        For Z = A ± ΔA + B ± ΔB:
        Z = A + B
        ΔZ = √(ΔA² + ΔB²)

        Parameters
        ----------
        values : List[float]
            Values to add
        uncertainties : List[float]
            Uncertainties for each value

        Returns
        -------
        tuple
            (result, uncertainty)

        Examples
        --------
        >>> # Add two measurements with uncertainties
        >>> result, error = analyzer.propagate_addition(
        ...     values=[10.5, 5.2],
        ...     uncertainties=[0.1, 0.2]
        ... )
        >>> print(f"Result: {result:.2f} ± {error:.2f}")
        """
        if len(values) != len(uncertainties):
            raise ValueError("Values and uncertainties must have same length")

        result = sum(values)
        uncertainty = np.sqrt(sum(u**2 for u in uncertainties))

        return (result, uncertainty)

    def propagate_multiplication(
        self,
        values: List[float],
        uncertainties: List[float]
    ) -> Tuple[float, float]:
        """
        Propagate uncertainty through multiplication/division.

        For Z = A × B:
        Z = A × B
        ΔZ/Z = √((ΔA/A)² + (ΔB/B)²)

        Parameters
        ----------
        values : List[float]
            Values to multiply
        uncertainties : List[float]
            Uncertainties for each value

        Returns
        -------
        tuple
            (result, uncertainty)

        Examples
        --------
        >>> # Multiply two measurements
        >>> result, error = analyzer.propagate_multiplication(
        ...     values=[10.0, 5.0],
        ...     uncertainties=[0.1, 0.2]
        ... )
        """
        if len(values) != len(uncertainties):
            raise ValueError("Values and uncertainties must have same length")

        if any(v == 0 for v in values):
            raise ValueError("Cannot propagate through zero values in multiplication")

        result = np.prod(values)

        # Relative uncertainties
        rel_uncertainties = [u / v for u, v in zip(uncertainties, values)]
        rel_uncertainty = np.sqrt(sum(ru**2 for ru in rel_uncertainties))

        uncertainty = result * rel_uncertainty

        return (result, uncertainty)

    def propagate_power(
        self,
        value: float,
        uncertainty: float,
        power: float
    ) -> Tuple[float, float]:
        """
        Propagate uncertainty through power operation.

        For Z = A^n:
        Z = A^n
        ΔZ/Z = |n| × (ΔA/A)

        Parameters
        ----------
        value : float
            Base value
        uncertainty : float
            Uncertainty in base
        power : float
            Exponent

        Returns
        -------
        tuple
            (result, uncertainty)

        Examples
        --------
        >>> # Square a measurement
        >>> result, error = analyzer.propagate_power(10.0, 0.1, power=2)
        """
        if value == 0:
            raise ValueError("Cannot propagate through zero value in power operation")

        result = value ** power
        rel_uncertainty = abs(power) * (uncertainty / value)
        uncertainty_result = result * rel_uncertainty

        return (result, uncertainty_result)

    def propagate_function(
        self,
        func: callable,
        values: List[float],
        uncertainties: List[float],
        delta: float = 1e-6
    ) -> Tuple[float, float]:
        """
        Propagate uncertainty through arbitrary function using numerical derivatives.

        For Z = f(A, B, ...):
        ΔZ = √(Σ(∂f/∂Xi × ΔXi)²)

        Parameters
        ----------
        func : callable
            Function to propagate through (takes list of values)
        values : List[float]
            Input values
        uncertainties : List[float]
            Uncertainties in inputs
        delta : float, default=1e-6
            Step size for numerical derivative

        Returns
        -------
        tuple
            (result, uncertainty)

        Examples
        --------
        >>> # Propagate through custom function
        >>> def my_func(x):
        ...     return x[0]**2 + np.sin(x[1])
        >>>
        >>> result, error = analyzer.propagate_function(
        ...     my_func,
        ...     values=[10.0, 0.5],
        ...     uncertainties=[0.1, 0.01]
        ... )
        """
        result = func(values)

        # Numerical partial derivatives
        variance = 0
        for i in range(len(values)):
            # Perturb i-th value
            values_plus = values.copy()
            values_plus[i] += delta

            # Partial derivative
            partial = (func(values_plus) - result) / delta

            # Add to variance
            variance += (partial * uncertainties[i]) ** 2

        uncertainty = np.sqrt(variance)

        return (result, uncertainty)

    def measurement_precision(
        self,
        column: str
    ) -> Dict[str, float]:
        """
        Analyze measurement precision using replicate data.

        Parameters
        ----------
        column : str
            Column name containing replicate measurements

        Returns
        -------
        Dict
            Precision metrics (std dev, CV, relative std dev)

        Examples
        --------
        >>> precision = analyzer.measurement_precision('pH')
        >>> print(f"CV = {precision['cv']:.1f}%")
        """
        series = self.data[column].dropna()

        std_dev = series.std(ddof=1)
        mean = series.mean()

        return {
            'mean': mean,
            'std_dev': std_dev,
            'variance': series.var(ddof=1),
            'cv': (std_dev / mean * 100) if mean != 0 else np.inf,
            'relative_std_dev': std_dev / mean if mean != 0 else np.inf,
            'n': len(series)
        }

    def pooled_standard_deviation(
        self,
        column: str,
        group_column: str
    ) -> float:
        """
        Calculate pooled standard deviation across groups.

        Used when combining data from multiple groups with similar variance.

        Parameters
        ----------
        column : str
            Measurement column
        group_column : str
            Grouping column

        Returns
        -------
        float
            Pooled standard deviation

        Examples
        --------
        >>> # Pooled std dev across different lab technicians
        >>> pooled_std = analyzer.pooled_standard_deviation('pH', 'technician')
        """
        grouped = self.data.groupby(group_column)[column]

        # Calculate variance and n for each group
        variances = []
        ns = []

        for name, group in grouped:
            group_data = group.dropna()
            if len(group_data) > 1:
                variances.append(group_data.var(ddof=1))
                ns.append(len(group_data))

        if not variances:
            return np.nan

        # Pooled variance
        numerator = sum((n - 1) * var for n, var in zip(ns, variances))
        denominator = sum(ns) - len(ns)

        if denominator <= 0:
            return np.nan

        pooled_var = numerator / denominator
        return np.sqrt(pooled_var)

    def significant_figures(
        self,
        value: float,
        uncertainty: float
    ) -> str:
        """
        Format value with appropriate significant figures based on uncertainty.

        Parameters
        ----------
        value : float
            Measured value
        uncertainty : float
            Uncertainty

        Returns
        -------
        str
            Formatted string with appropriate sig figs

        Examples
        --------
        >>> formatted = analyzer.significant_figures(7.234, 0.05)
        >>> print(formatted)  # "7.23 ± 0.05"
        """
        if uncertainty == 0:
            return f"{value}"

        # Determine precision from uncertainty
        log_uncertainty = np.floor(np.log10(abs(uncertainty)))
        decimals = int(-log_uncertainty) if log_uncertainty < 0 else 0

        # Round both to same precision
        rounded_value = round(value, decimals)
        rounded_uncertainty = round(uncertainty, decimals)

        return f"{rounded_value:.{decimals}f} ± {rounded_uncertainty:.{decimals}f}"

    def error_summary(
        self,
        column: str,
        confidence: float = 0.95
    ) -> Dict:
        """
        Generate comprehensive error summary for a column.

        Parameters
        ----------
        column : str
            Column name
        confidence : float, default=0.95
            Confidence level for CI

        Returns
        -------
        Dict
            Complete error analysis summary

        Examples
        --------
        >>> summary = analyzer.error_summary('pH', confidence=0.95)
        >>> print(f"pH = {summary['mean']:.2f} ± {summary['sem']:.2f}")
        >>> print(f"95% CI: [{summary['ci_lower']:.2f}, {summary['ci_upper']:.2f}]")
        """
        series = self.data[column].dropna()

        mean = series.mean()
        std = series.std(ddof=1)
        sem = scipy_stats.sem(series)
        n = len(series)

        # Confidence interval
        df = n - 1
        t_crit = scipy_stats.t.ppf((1 + confidence) / 2, df)
        margin = t_crit * sem

        return {
            'column': column,
            'n': n,
            'mean': mean,
            'std': std,
            'sem': sem,
            'cv': (std / mean * 100) if mean != 0 else np.inf,
            'confidence_level': confidence,
            'ci_lower': mean - margin,
            'ci_upper': mean + margin,
            'margin_of_error': margin,
            'formatted': self.significant_figures(mean, sem)
        }

    def __repr__(self) -> str:
        """String representation of the ErrorAnalyzer."""
        return f"ErrorAnalyzer(data_shape={self.data.shape})"
