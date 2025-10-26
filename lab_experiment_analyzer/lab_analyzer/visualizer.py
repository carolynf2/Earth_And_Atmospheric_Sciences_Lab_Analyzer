"""
Lab Visualizer Module
======================

Create publication-ready visualizations for laboratory data.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, List, Tuple, Union, Dict
import warnings


class LabVisualizer:
    """
    Create professional visualizations for laboratory experiment data.

    Supports distribution plots, scatter plots, time series, comparison charts,
    Q-Q plots, and plots with error bars.
    """

    def __init__(self, style: str = 'seaborn-v0_8'):
        """
        Initialize the LabVisualizer.

        Parameters
        ----------
        style : str, default='seaborn-v0_8'
            Matplotlib style
        """
        try:
            plt.style.use(style)
        except Exception:
            warnings.warn(f"Style '{style}' not available. Using default.")

        sns.set_palette("deep")
        self.figures = []

    def plot_distribution(
        self,
        data: pd.Series,
        outliers: Optional[pd.Series] = None,
        title: Optional[str] = None,
        xlabel: Optional[str] = None,
        bins: int = 30,
        figsize: Tuple[int, int] = (10, 6)
    ) -> plt.Figure:
        """
        Plot histogram with KDE overlay.

        Parameters
        ----------
        data : pd.Series
            Data to plot
        outliers : pd.Series, optional
            Boolean series indicating outliers to highlight
        title : str, optional
            Plot title
        xlabel : str, optional
            X-axis label
        bins : int, default=30
            Number of histogram bins
        figsize : tuple, default=(10, 6)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> viz = LabVisualizer()
        >>> viz.plot_distribution(data['pH'], title='pH Distribution')
        >>> viz.show_all()
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Plot histogram and KDE
        data_clean = data.dropna()
        ax.hist(data_clean, bins=bins, density=True, alpha=0.6,
                color='steelblue', edgecolor='black', label='Data')

        # KDE
        data_clean.plot.kde(ax=ax, color='darkblue', linewidth=2, label='KDE')

        # Highlight outliers if provided
        if outliers is not None and outliers.any():
            outlier_data = data[outliers]
            ax.scatter(outlier_data, np.zeros_like(outlier_data),
                      color='red', s=100, zorder=5, marker='X',
                      label=f'Outliers ({outliers.sum()})')

        ax.set_xlabel(xlabel or data.name or 'Value', fontsize=12)
        ax.set_ylabel('Density', fontsize=12)
        ax.set_title(title or f'Distribution of {data.name}', fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def plot_boxplot(
        self,
        data: Union[pd.Series, pd.DataFrame],
        column: Optional[str] = None,
        group_by: Optional[str] = None,
        title: Optional[str] = None,
        figsize: Tuple[int, int] = (10, 6)
    ) -> plt.Figure:
        """
        Create box plot showing distribution and outliers.

        Parameters
        ----------
        data : pd.Series or pd.DataFrame
            Data to plot
        column : str, optional
            Column name if data is DataFrame
        group_by : str, optional
            Column to group by
        title : str, optional
            Plot title
        figsize : tuple, default=(10, 6)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> # Single box plot
        >>> viz.plot_boxplot(data['pH'])
        >>>
        >>> # Grouped box plot
        >>> viz.plot_boxplot(data, column='pH', group_by='location')
        """
        fig, ax = plt.subplots(figsize=figsize)

        if isinstance(data, pd.DataFrame):
            if group_by:
                data.boxplot(column=column, by=group_by, ax=ax, patch_artist=True)
                plt.suptitle('')  # Remove default title
            elif column:
                ax.boxplot([data[column].dropna()], labels=[column], patch_artist=True)
        else:
            ax.boxplot([data.dropna()], labels=[data.name or 'Data'], patch_artist=True)

        ax.set_title(title or 'Box Plot', fontsize=14, fontweight='bold')
        ax.set_ylabel('Value', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def plot_scatter_with_error(
        self,
        x: pd.Series,
        y: pd.Series,
        xerr: Optional[pd.Series] = None,
        yerr: Optional[pd.Series] = None,
        title: Optional[str] = None,
        xlabel: Optional[str] = None,
        ylabel: Optional[str] = None,
        regression: bool = False,
        figsize: Tuple[int, int] = (10, 6)
    ) -> plt.Figure:
        """
        Create scatter plot with optional error bars and regression line.

        Parameters
        ----------
        x : pd.Series
            X-axis data
        y : pd.Series
            Y-axis data
        xerr : pd.Series, optional
            X-axis error bars
        yerr : pd.Series, optional
            Y-axis error bars
        title : str, optional
            Plot title
        xlabel : str, optional
            X-axis label
        ylabel : str, optional
            Y-axis label
        regression : bool, default=False
            Whether to add regression line
        figsize : tuple, default=(10, 6)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> viz.plot_scatter_with_error(
        ...     data['concentration'],
        ...     data['absorbance'],
        ...     yerr=data['abs_error'],
        ...     regression=True,
        ...     title='Calibration Curve'
        ... )
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Scatter plot with error bars
        ax.errorbar(x, y, xerr=xerr, yerr=yerr, fmt='o', markersize=8,
                   capsize=5, capthick=2, color='steelblue',
                   ecolor='gray', label='Data')

        # Add regression line
        if regression:
            # Remove NaN values
            mask = ~(x.isna() | y.isna())
            x_clean = x[mask]
            y_clean = y[mask]

            # Linear fit
            coeffs = np.polyfit(x_clean, y_clean, 1)
            poly = np.poly1d(coeffs)

            x_line = np.linspace(x_clean.min(), x_clean.max(), 100)
            y_line = poly(x_line)

            ax.plot(x_line, y_line, 'r--', linewidth=2,
                   label=f'y = {coeffs[0]:.3f}x + {coeffs[1]:.3f}')

            # Calculate R²
            y_pred = poly(x_clean)
            ss_res = np.sum((y_clean - y_pred) ** 2)
            ss_tot = np.sum((y_clean - y_clean.mean()) ** 2)
            r_squared = 1 - (ss_res / ss_tot)

            ax.text(0.05, 0.95, f'R² = {r_squared:.4f}',
                   transform=ax.transAxes, fontsize=12,
                   verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        ax.set_xlabel(xlabel or x.name or 'X', fontsize=12)
        ax.set_ylabel(ylabel or y.name or 'Y', fontsize=12)
        ax.set_title(title or 'Scatter Plot', fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def plot_time_series(
        self,
        data: pd.DataFrame,
        time_column: str,
        value_columns: Union[str, List[str]],
        title: Optional[str] = None,
        ylabel: Optional[str] = None,
        figsize: Tuple[int, int] = (12, 6)
    ) -> plt.Figure:
        """
        Plot time series data.

        Parameters
        ----------
        data : pd.DataFrame
            Data with time series
        time_column : str
            Column containing time/date
        value_columns : str or List[str]
            Column(s) to plot
        title : str, optional
            Plot title
        ylabel : str, optional
            Y-axis label
        figsize : tuple, default=(12, 6)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> viz.plot_time_series(
        ...     data,
        ...     time_column='time',
        ...     value_columns=['temperature', 'pressure'],
        ...     title='Environmental Measurements Over Time'
        ... )
        """
        fig, ax = plt.subplots(figsize=figsize)

        if isinstance(value_columns, str):
            value_columns = [value_columns]

        for col in value_columns:
            ax.plot(data[time_column], data[col], marker='o',
                   linewidth=2, label=col)

        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel(ylabel or 'Value', fontsize=12)
        ax.set_title(title or 'Time Series', fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)

        # Rotate x-axis labels if dates
        plt.xticks(rotation=45, ha='right')

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def plot_comparison_bars(
        self,
        data: pd.DataFrame,
        groups: str,
        measure: str,
        errors: Optional[str] = None,
        title: Optional[str] = None,
        ylabel: Optional[str] = None,
        figsize: Tuple[int, int] = (10, 6)
    ) -> plt.Figure:
        """
        Create bar chart comparing groups with error bars.

        Parameters
        ----------
        data : pd.DataFrame
            Data to plot
        groups : str
            Column containing group names
        measure : str
            Column containing measurements
        errors : str, optional
            Column containing error values
        title : str, optional
            Plot title
        ylabel : str, optional
            Y-axis label
        figsize : tuple, default=(10, 6)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> # Compare average pH across different locations
        >>> summary = data.groupby('location')['pH'].agg(['mean', 'std'])
        >>> viz.plot_comparison_bars(
        ...     summary,
        ...     groups=summary.index,
        ...     measure='mean',
        ...     errors='std'
        ... )
        """
        fig, ax = plt.subplots(figsize=figsize)

        grouped = data.groupby(groups)[measure].agg(['mean', 'std', 'count'])

        x_pos = np.arange(len(grouped))

        yerr_values = grouped['std'] if errors is None else data.groupby(groups)[errors].mean()

        ax.bar(x_pos, grouped['mean'], yerr=yerr_values,
              capsize=5, alpha=0.7, color='steelblue',
              edgecolor='black', error_kw={'linewidth': 2})

        ax.set_xticks(x_pos)
        ax.set_xticklabels(grouped.index, rotation=45, ha='right')
        ax.set_ylabel(ylabel or measure, fontsize=12)
        ax.set_title(title or f'{measure} by {groups}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def plot_qq(
        self,
        data: pd.Series,
        title: Optional[str] = None,
        figsize: Tuple[int, int] = (8, 8)
    ) -> plt.Figure:
        """
        Create Q-Q plot to check normality.

        Parameters
        ----------
        data : pd.Series
            Data to check for normality
        title : str, optional
            Plot title
        figsize : tuple, default=(8, 8)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> viz.plot_qq(data['pH'], title='Q-Q Plot for pH')
        """
        from scipy import stats as scipy_stats

        fig, ax = plt.subplots(figsize=figsize)

        data_clean = data.dropna()

        # Generate Q-Q plot
        scipy_stats.probplot(data_clean, dist="norm", plot=ax)

        ax.set_title(title or f'Q-Q Plot: {data.name}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def plot_violin(
        self,
        data: pd.DataFrame,
        column: str,
        group_by: Optional[str] = None,
        title: Optional[str] = None,
        figsize: Tuple[int, int] = (10, 6)
    ) -> plt.Figure:
        """
        Create violin plot showing distribution.

        Parameters
        ----------
        data : pd.DataFrame
            Data to plot
        column : str
            Column to plot
        group_by : str, optional
            Column to group by
        title : str, optional
            Plot title
        figsize : tuple, default=(10, 6)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> viz.plot_violin(data, column='pH', group_by='location')
        """
        fig, ax = plt.subplots(figsize=figsize)

        if group_by:
            sns.violinplot(data=data, x=group_by, y=column, ax=ax)
            plt.xticks(rotation=45, ha='right')
        else:
            sns.violinplot(y=data[column], ax=ax)

        ax.set_title(title or f'Violin Plot: {column}', fontsize=14, fontweight='bold')
        ax.set_ylabel(column, fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def plot_correlation_heatmap(
        self,
        data: pd.DataFrame,
        columns: Optional[List[str]] = None,
        title: Optional[str] = None,
        figsize: Tuple[int, int] = (10, 8)
    ) -> plt.Figure:
        """
        Create correlation heatmap.

        Parameters
        ----------
        data : pd.DataFrame
            Data
        columns : List[str], optional
            Columns to include
        title : str, optional
            Plot title
        figsize : tuple, default=(10, 8)
            Figure size

        Returns
        -------
        matplotlib.Figure
            The created figure

        Examples
        --------
        >>> viz.plot_correlation_heatmap(
        ...     data,
        ...     columns=['pH', 'temperature', 'salinity']
        ... )
        """
        fig, ax = plt.subplots(figsize=figsize)

        if columns:
            corr = data[columns].corr()
        else:
            corr = data.select_dtypes(include=[np.number]).corr()

        sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm',
                   center=0, square=True, linewidths=1,
                   cbar_kws={'label': 'Correlation'}, ax=ax)

        ax.set_title(title or 'Correlation Matrix', fontsize=14, fontweight='bold')

        plt.tight_layout()
        self.figures.append(fig)

        return fig

    def save_all_figures(
        self,
        directory: str = '.',
        prefix: str = 'lab_plot',
        format: str = 'png',
        dpi: int = 300
    ):
        """
        Save all created figures to files.

        Parameters
        ----------
        directory : str, default='.'
            Directory to save figures
        prefix : str, default='lab_plot'
            Prefix for filenames
        format : str, default='png'
            Image format
        dpi : int, default=300
            Resolution for raster formats
        """
        for i, fig in enumerate(self.figures):
            filename = f"{directory}/{prefix}_{i+1}.{format}"
            fig.savefig(filename, dpi=dpi, bbox_inches='tight')
            print(f"Saved: {filename}")

    def show_all(self):
        """Display all created figures."""
        plt.show()

    def clear_figures(self):
        """Close and clear all figures."""
        for fig in self.figures:
            plt.close(fig)
        self.figures = []

    def __repr__(self) -> str:
        """String representation of the LabVisualizer."""
        return f"LabVisualizer(figures={len(self.figures)})"
