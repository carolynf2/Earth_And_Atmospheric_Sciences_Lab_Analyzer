"""
Outlier Detector Module
========================

Detect outliers in laboratory data using multiple statistical methods.
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, Tuple, Union
from scipy import stats as scipy_stats
import warnings


class OutlierDetector:
    """
    Detect outliers using multiple statistical methods.

    Supports Z-score, Modified Z-score (MAD), IQR, Grubbs' test,
    and Dixon's Q test methods.
    """

    def __init__(self, data: pd.DataFrame):
        """
        Initialize the OutlierDetector.

        Parameters
        ----------
        data : pd.DataFrame
            Laboratory data to analyze
        """
        self.data = data
        self.outliers = {}

    def zscore(
        self,
        column: str,
        threshold: float = 3.0,
        population: bool = False
    ) -> pd.Series:
        """
        Detect outliers using Z-score method.

        Points with |Z-score| > threshold are considered outliers.
        Standard threshold is 3.0 (99.7% of data within ±3σ).

        Parameters
        ----------
        column : str
            Column name to analyze
        threshold : float, default=3.0
            Z-score threshold (typically 2.5-3.5)
        population : bool, default=False
            Use population std (ddof=0) vs sample std (ddof=1)

        Returns
        -------
        pd.Series
            Boolean series where True indicates an outlier

        Examples
        --------
        >>> detector = OutlierDetector(data)
        >>> outliers = detector.zscore('pH', threshold=3.0)
        >>> print(f"Found {outliers.sum()} outliers")
        >>> print(data[outliers])  # View outlier values
        """
        if column not in self.data.columns:
            raise ValueError(f"Column '{column}' not found in data")

        series = self.data[column].dropna()
        ddof = 0 if population else 1

        mean = series.mean()
        std = series.std(ddof=ddof)

        if std == 0:
            warnings.warn(f"Standard deviation is zero for '{column}'")
            return pd.Series(False, index=series.index)

        z_scores = np.abs((series - mean) / std)
        outliers = z_scores > threshold

        # Store results
        self.outliers[f'{column}_zscore'] = {
            'method': 'Z-Score',
            'threshold': threshold,
            'outliers': outliers,
            'count': outliers.sum(),
            'z_scores': z_scores
        }

        return outliers

    def modified_zscore(
        self,
        column: str,
        threshold: float = 3.5
    ) -> pd.Series:
        """
        Detect outliers using Modified Z-score (MAD-based).

        More robust than standard Z-score for non-normal distributions.
        Uses Median Absolute Deviation (MAD) instead of standard deviation.

        Modified Z-score = 0.6745 * (X - median) / MAD

        Parameters
        ----------
        column : str
            Column name to analyze
        threshold : float, default=3.5
            Modified Z-score threshold

        Returns
        -------
        pd.Series
            Boolean series indicating outliers

        Examples
        --------
        >>> outliers = detector.modified_zscore('temperature', threshold=3.5)
        """
        if column not in self.data.columns:
            raise ValueError(f"Column '{column}' not found in data")

        series = self.data[column].dropna()

        median = series.median()
        mad = np.median(np.abs(series - median))

        if mad == 0:
            warnings.warn(f"MAD is zero for '{column}'")
            return pd.Series(False, index=series.index)

        # Modified Z-score
        modified_z_scores = 0.6745 * (series - median) / mad
        outliers = np.abs(modified_z_scores) > threshold

        self.outliers[f'{column}_modified_zscore'] = {
            'method': 'Modified Z-Score (MAD)',
            'threshold': threshold,
            'outliers': outliers,
            'count': outliers.sum(),
            'modified_z_scores': modified_z_scores
        }

        return outliers

    def iqr_method(
        self,
        column: str,
        multiplier: float = 1.5
    ) -> pd.Series:
        """
        Detect outliers using Interquartile Range (IQR) method.

        Outliers are values outside:
        [Q1 - multiplier*IQR, Q3 + multiplier*IQR]

        Parameters
        ----------
        column : str
            Column name to analyze
        multiplier : float, default=1.5
            IQR multiplier (1.5 for outliers, 3.0 for extreme outliers)

        Returns
        -------
        pd.Series
            Boolean series indicating outliers

        Examples
        --------
        >>> outliers = detector.iqr_method('pH', multiplier=1.5)
        >>> extreme = detector.iqr_method('pH', multiplier=3.0)
        """
        if column not in self.data.columns:
            raise ValueError(f"Column '{column}' not found in data")

        series = self.data[column].dropna()

        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1

        lower_bound = Q1 - multiplier * IQR
        upper_bound = Q3 + multiplier * IQR

        outliers = (series < lower_bound) | (series > upper_bound)

        self.outliers[f'{column}_iqr'] = {
            'method': 'IQR',
            'multiplier': multiplier,
            'lower_bound': lower_bound,
            'upper_bound': upper_bound,
            'outliers': outliers,
            'count': outliers.sum()
        }

        return outliers

    def grubbs_test(
        self,
        column: str,
        alpha: float = 0.05
    ) -> Tuple[bool, Dict]:
        """
        Perform Grubbs' test for a single outlier.

        Tests if the maximum or minimum value is an outlier.
        Assumes data is normally distributed.

        Parameters
        ----------
        column : str
            Column name to analyze
        alpha : float, default=0.05
            Significance level

        Returns
        -------
        tuple
            (is_outlier, results_dict)

        Examples
        --------
        >>> is_outlier, results = detector.grubbs_test('pH', alpha=0.05)
        >>> if is_outlier:
        ...     print(f"Outlier detected: {results['outlier_value']}")
        """
        if column not in self.data.columns:
            raise ValueError(f"Column '{column}' not found in data")

        series = self.data[column].dropna()
        n = len(series)

        if n < 3:
            return False, {'error': 'Need at least 3 data points'}

        mean = series.mean()
        std = series.std(ddof=1)

        # Find most extreme value
        abs_deviations = np.abs(series - mean)
        max_idx = abs_deviations.idxmax()
        max_deviation = abs_deviations.max()

        # Calculate Grubbs statistic
        G = max_deviation / std

        # Critical value from t-distribution
        t_crit = scipy_stats.t.ppf(1 - alpha / (2 * n), n - 2)
        G_crit = ((n - 1) / np.sqrt(n)) * np.sqrt(t_crit**2 / (n - 2 + t_crit**2))

        is_outlier = G > G_crit

        results = {
            'method': "Grubbs' Test",
            'statistic': G,
            'critical_value': G_crit,
            'p_value': alpha,
            'is_outlier': is_outlier,
            'outlier_index': max_idx if is_outlier else None,
            'outlier_value': series[max_idx] if is_outlier else None
        }

        return is_outlier, results

    def dixon_q_test(
        self,
        column: str,
        alpha: float = 0.05
    ) -> Tuple[bool, Dict]:
        """
        Perform Dixon's Q test for outliers in small samples.

        Best for sample sizes n = 3 to 30.
        Tests if minimum or maximum value is an outlier.

        Parameters
        ----------
        column : str
            Column name to analyze
        alpha : float, default=0.05
            Significance level

        Returns
        -------
        tuple
            (is_outlier, results_dict)

        Examples
        --------
        >>> is_outlier, results = detector.dixon_q_test('conductivity')
        """
        if column not in self.data.columns:
            raise ValueError(f"Column '{column}' not found in data")

        series = self.data[column].dropna().sort_values()
        n = len(series)

        if n < 3 or n > 30:
            warnings.warn("Dixon's Q test is designed for sample sizes 3-30")

        if n < 3:
            return False, {'error': 'Need at least 3 data points'}

        values = series.values

        # Calculate Q for both ends
        Q_min = (values[1] - values[0]) / (values[-1] - values[0])
        Q_max = (values[-1] - values[-2]) / (values[-1] - values[0])

        # Critical values for Dixon's Q test (alpha=0.05)
        critical_values = {
            3: 0.970, 4: 0.829, 5: 0.710, 6: 0.625, 7: 0.568,
            8: 0.526, 9: 0.493, 10: 0.466, 12: 0.426, 14: 0.395,
            16: 0.372, 18: 0.354, 20: 0.338, 25: 0.317, 30: 0.298
        }

        # Get critical value (use closest sample size)
        Q_crit = critical_values.get(n, 0.3)  # Default for large n

        is_outlier_min = Q_min > Q_crit
        is_outlier_max = Q_max > Q_crit

        results = {
            'method': "Dixon's Q Test",
            'Q_min': Q_min,
            'Q_max': Q_max,
            'critical_value': Q_crit,
            'is_outlier': is_outlier_min or is_outlier_max,
            'outlier_position': 'minimum' if is_outlier_min else ('maximum' if is_outlier_max else None),
            'outlier_value': values[0] if is_outlier_min else (values[-1] if is_outlier_max else None)
        }

        return is_outlier_min or is_outlier_max, results

    def detect_all_methods(
        self,
        column: str,
        zscore_threshold: float = 3.0,
        iqr_multiplier: float = 1.5
    ) -> Dict[str, pd.Series]:
        """
        Apply all outlier detection methods.

        Parameters
        ----------
        column : str
            Column name to analyze
        zscore_threshold : float, default=3.0
            Threshold for Z-score method
        iqr_multiplier : float, default=1.5
            Multiplier for IQR method

        Returns
        -------
        Dict[str, pd.Series]
            Dictionary mapping method names to outlier boolean series

        Examples
        --------
        >>> results = detector.detect_all_methods('pH')
        >>> for method, outliers in results.items():
        ...     print(f"{method}: {outliers.sum()} outliers")
        """
        results = {}

        # Z-score
        try:
            results['zscore'] = self.zscore(column, threshold=zscore_threshold)
        except Exception as e:
            warnings.warn(f"Z-score failed: {e}")

        # Modified Z-score
        try:
            results['modified_zscore'] = self.modified_zscore(column)
        except Exception as e:
            warnings.warn(f"Modified Z-score failed: {e}")

        # IQR
        try:
            results['iqr'] = self.iqr_method(column, multiplier=iqr_multiplier)
        except Exception as e:
            warnings.warn(f"IQR method failed: {e}")

        return results

    def consensus_outliers(
        self,
        column: str,
        min_methods: int = 2
    ) -> pd.Series:
        """
        Identify outliers flagged by multiple methods (consensus).

        Parameters
        ----------
        column : str
            Column name to analyze
        min_methods : int, default=2
            Minimum number of methods that must agree

        Returns
        -------
        pd.Series
            Boolean series of consensus outliers

        Examples
        --------
        >>> # Only flag as outlier if 2+ methods agree
        >>> consensus = detector.consensus_outliers('pH', min_methods=2)
        """
        all_results = self.detect_all_methods(column)

        # Align all series to same index
        aligned = pd.DataFrame(all_results)

        # Count how many methods flag each point
        outlier_count = aligned.sum(axis=1)

        return outlier_count >= min_methods

    def get_outlier_summary(self) -> pd.DataFrame:
        """
        Get summary of all outlier detection results.

        Returns
        -------
        pd.DataFrame
            Summary table of outlier detection results
        """
        if not self.outliers:
            return pd.DataFrame()

        summary_data = []
        for key, result in self.outliers.items():
            summary_data.append({
                'column_method': key,
                'method': result['method'],
                'count': result['count'],
                'threshold': result.get('threshold', result.get('multiplier', 'N/A'))
            })

        return pd.DataFrame(summary_data)

    def get_outlier_values(
        self,
        column: str,
        method: str = 'zscore'
    ) -> pd.DataFrame:
        """
        Get the actual outlier data points.

        Parameters
        ----------
        column : str
            Column name
        method : str, default='zscore'
            Detection method used

        Returns
        -------
        pd.DataFrame
            Outlier data points with their values

        Examples
        --------
        >>> outliers_data = detector.get_outlier_values('pH', method='zscore')
        >>> print(outliers_data)
        """
        key = f'{column}_{method}'

        if key not in self.outliers:
            raise ValueError(f"No outliers detected for '{key}'. Run detection first.")

        outlier_mask = self.outliers[key]['outliers']
        outlier_data = self.data[outlier_mask].copy()

        # Add Z-scores or other stats if available
        if 'z_scores' in self.outliers[key]:
            outlier_data['z_score'] = self.outliers[key]['z_scores'][outlier_mask]

        return outlier_data

    def remove_outliers(
        self,
        column: str,
        method: str = 'zscore',
        **kwargs
    ) -> pd.DataFrame:
        """
        Return data with outliers removed.

        Parameters
        ----------
        column : str
            Column name
        method : str, default='zscore'
            Detection method
        **kwargs
            Arguments for detection method

        Returns
        -------
        pd.DataFrame
            Data with outliers removed

        Examples
        --------
        >>> clean_data = detector.remove_outliers('pH', method='zscore', threshold=3.0)
        """
        # Detect outliers
        if method == 'zscore':
            outliers = self.zscore(column, **kwargs)
        elif method == 'modified_zscore':
            outliers = self.modified_zscore(column, **kwargs)
        elif method == 'iqr':
            outliers = self.iqr_method(column, **kwargs)
        else:
            raise ValueError(f"Unknown method: {method}")

        # Return data without outliers
        return self.data[~outliers]

    def __repr__(self) -> str:
        """String representation of the OutlierDetector."""
        return f"OutlierDetector(data_shape={self.data.shape}, detections={len(self.outliers)})"
