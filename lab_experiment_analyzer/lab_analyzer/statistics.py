"""
Statistics Module
=================

Calculate descriptive statistics for laboratory experiment data.
"""

import pandas as pd
import numpy as np
from typing import Optional, Union, Dict, List
from scipy import stats as scipy_stats


class Statistics:
    """
    Calculate comprehensive descriptive statistics for lab data.

    Provides both sample and population statistics, grouped analyses,
    and various measures of central tendency and dispersion.
    """

    def __init__(self, data: pd.DataFrame):
        """
        Initialize the Statistics analyzer.

        Parameters
        ----------
        data : pd.DataFrame
            Laboratory data to analyze
        """
        self.data = data

    def describe(
        self,
        column: str,
        population: bool = False
    ) -> Dict[str, float]:
        """
        Calculate comprehensive descriptive statistics for a column.

        Parameters
        ----------
        column : str
            Column name to analyze
        population : bool, default=False
            If True, calculate population statistics (ddof=0)
            If False, calculate sample statistics (ddof=1)

        Returns
        -------
        Dict[str, float]
            Dictionary of descriptive statistics

        Examples
        --------
        >>> stats = Statistics(data)
        >>> summary = stats.describe('pH')
        >>> print(f"Mean: {summary['mean']:.2f} ± {summary['std']:.2f}")
        """
        if column not in self.data.columns:
            raise ValueError(f"Column '{column}' not found in data")

        series = self.data[column].dropna()
        ddof = 0 if population else 1

        return {
            'count': len(series),
            'mean': series.mean(),
            'median': series.median(),
            'mode': series.mode().iloc[0] if len(series.mode()) > 0 else np.nan,
            'std': series.std(ddof=ddof),
            'variance': series.var(ddof=ddof),
            'sem': scipy_stats.sem(series, ddof=ddof) if len(series) > 1 else np.nan,
            'min': series.min(),
            'max': series.max(),
            'range': series.max() - series.min(),
            'q25': series.quantile(0.25),
            'q50': series.quantile(0.50),
            'q75': series.quantile(0.75),
            'iqr': series.quantile(0.75) - series.quantile(0.25),
            'cv': (series.std(ddof=ddof) / series.mean() * 100) if series.mean() != 0 else np.nan,
            'skewness': scipy_stats.skew(series, nan_policy='omit'),
            'kurtosis': scipy_stats.kurtosis(series, nan_policy='omit'),
        }

    def summary_table(
        self,
        columns: Optional[List[str]] = None,
        population: bool = False
    ) -> pd.DataFrame:
        """
        Create a summary statistics table for multiple columns.

        Parameters
        ----------
        columns : List[str], optional
            Columns to include. If None, use all numeric columns
        population : bool, default=False
            Calculate population vs sample statistics

        Returns
        -------
        pd.DataFrame
            Summary table with statistics for each column

        Examples
        --------
        >>> summary = stats.summary_table(['pH', 'temperature', 'salinity'])
        >>> print(summary)
        """
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()

        summaries = []
        for col in columns:
            try:
                stats_dict = self.describe(col, population=population)
                stats_dict['variable'] = col
                summaries.append(stats_dict)
            except Exception as e:
                print(f"Warning: Could not calculate statistics for '{col}': {e}")

        if summaries:
            df = pd.DataFrame(summaries)
            # Reorder columns to put variable first
            cols = ['variable'] + [c for c in df.columns if c != 'variable']
            return df[cols]
        else:
            return pd.DataFrame()

    def grouped_statistics(
        self,
        measure_column: str,
        group_column: str,
        statistic: str = 'mean'
    ) -> pd.DataFrame:
        """
        Calculate statistics grouped by a categorical variable.

        Parameters
        ----------
        measure_column : str
            Column containing measurements
        group_column : str
            Column containing groups/categories
        statistic : str, default='mean'
            Statistic to calculate ('mean', 'median', 'std', 'count', etc.)

        Returns
        -------
        pd.DataFrame
            Statistics for each group

        Examples
        --------
        >>> # Compare pH across different locations
        >>> grouped = stats.grouped_statistics('pH', 'location', 'mean')
        """
        if measure_column not in self.data.columns:
            raise ValueError(f"Column '{measure_column}' not found")
        if group_column not in self.data.columns:
            raise ValueError(f"Column '{group_column}' not found")

        grouped = self.data.groupby(group_column)[measure_column]

        if statistic == 'describe':
            return grouped.describe()
        else:
            result = grouped.agg(statistic)
            return pd.DataFrame({group_column: result.index, statistic: result.values})

    def coefficient_of_variation(
        self,
        column: str,
        percent: bool = True
    ) -> float:
        """
        Calculate coefficient of variation (CV).

        CV = (std / mean) * 100%

        Parameters
        ----------
        column : str
            Column name
        percent : bool, default=True
            Return as percentage

        Returns
        -------
        float
            Coefficient of variation

        Examples
        --------
        >>> cv = stats.coefficient_of_variation('pH')
        >>> print(f"CV = {cv:.2f}%")
        """
        series = self.data[column].dropna()
        mean = series.mean()

        if mean == 0:
            return np.inf

        cv = series.std() / mean

        return cv * 100 if percent else cv

    def confidence_interval(
        self,
        column: str,
        confidence: float = 0.95
    ) -> tuple:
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
            (lower_bound, upper_bound) of confidence interval

        Examples
        --------
        >>> lower, upper = stats.confidence_interval('pH', confidence=0.95)
        >>> print(f"95% CI: [{lower:.2f}, {upper:.2f}]")
        """
        series = self.data[column].dropna()

        mean = series.mean()
        sem = scipy_stats.sem(series)
        n = len(series)

        # Use t-distribution for small samples
        df = n - 1
        t_crit = scipy_stats.t.ppf((1 + confidence) / 2, df)

        margin = t_crit * sem

        return (mean - margin, mean + margin)

    def percentile(
        self,
        column: str,
        percentile: Union[float, List[float]]
    ) -> Union[float, Dict[float, float]]:
        """
        Calculate specific percentile(s).

        Parameters
        ----------
        column : str
            Column name
        percentile : float or List[float]
            Percentile(s) to calculate (0-100)

        Returns
        -------
        float or Dict
            Percentile value(s)

        Examples
        --------
        >>> p95 = stats.percentile('pH', 95)
        >>> percentiles = stats.percentile('pH', [25, 50, 75, 95, 99])
        """
        series = self.data[column].dropna()

        if isinstance(percentile, (int, float)):
            return series.quantile(percentile / 100)
        else:
            return {p: series.quantile(p / 100) for p in percentile}

    def moment(
        self,
        column: str,
        moment: int = 2
    ) -> float:
        """
        Calculate statistical moment about the mean.

        Parameters
        ----------
        column : str
            Column name
        moment : int, default=2
            Which moment (2=variance, 3=skewness, 4=kurtosis)

        Returns
        -------
        float
            Statistical moment
        """
        series = self.data[column].dropna()
        return scipy_stats.moment(series, moment=moment)

    def range_rule_outliers(
        self,
        column: str
    ) -> Dict[str, float]:
        """
        Use range rule of thumb to identify potential outliers.

        Unusual values: outside [mean - 2*std, mean + 2*std]
        Outliers: outside [mean - 3*std, mean + 3*std]

        Parameters
        ----------
        column : str
            Column name

        Returns
        -------
        Dict
            Lower and upper bounds for unusual values and outliers
        """
        series = self.data[column].dropna()
        mean = series.mean()
        std = series.std()

        return {
            'unusual_lower': mean - 2 * std,
            'unusual_upper': mean + 2 * std,
            'outlier_lower': mean - 3 * std,
            'outlier_upper': mean + 3 * std,
        }

    def correlation_matrix(
        self,
        columns: Optional[List[str]] = None,
        method: str = 'pearson'
    ) -> pd.DataFrame:
        """
        Calculate correlation matrix for numeric columns.

        Parameters
        ----------
        columns : List[str], optional
            Columns to include. If None, use all numeric columns
        method : str, default='pearson'
            Correlation method ('pearson', 'spearman', 'kendall')

        Returns
        -------
        pd.DataFrame
            Correlation matrix

        Examples
        --------
        >>> corr = stats.correlation_matrix(['pH', 'temperature', 'salinity'])
        """
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()

        return self.data[columns].corr(method=method)

    def normality_test(
        self,
        column: str,
        test: str = 'shapiro'
    ) -> Dict[str, float]:
        """
        Test for normality of distribution.

        Parameters
        ----------
        column : str
            Column name
        test : str, default='shapiro'
            Test to use ('shapiro', 'normaltest', 'anderson')

        Returns
        -------
        Dict
            Test results with statistic and p-value

        Examples
        --------
        >>> result = stats.normality_test('pH', test='shapiro')
        >>> if result['p_value'] > 0.05:
        ...     print("Data appears normally distributed")
        """
        series = self.data[column].dropna()

        if test == 'shapiro':
            statistic, p_value = scipy_stats.shapiro(series)
            return {
                'test': 'Shapiro-Wilk',
                'statistic': statistic,
                'p_value': p_value,
                'is_normal': p_value > 0.05
            }
        elif test == 'normaltest':
            statistic, p_value = scipy_stats.normaltest(series)
            return {
                'test': "D'Agostino-Pearson",
                'statistic': statistic,
                'p_value': p_value,
                'is_normal': p_value > 0.05
            }
        elif test == 'anderson':
            result = scipy_stats.anderson(series)
            return {
                'test': 'Anderson-Darling',
                'statistic': result.statistic,
                'critical_values': result.critical_values.tolist(),
                'significance_levels': result.significance_level.tolist()
            }
        else:
            raise ValueError(f"Unknown test: {test}")

    def __repr__(self) -> str:
        """String representation of the Statistics analyzer."""
        n_cols = len(self.data.select_dtypes(include=[np.number]).columns)
        return f"Statistics(data_shape={self.data.shape}, numeric_columns={n_cols})"
