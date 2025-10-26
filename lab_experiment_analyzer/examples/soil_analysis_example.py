"""
Soil Analysis Example
======================

Comprehensive example demonstrating the Lab Experiment Analyzer
for soil chemistry data.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lab_analyzer import (
    LabData,
    Statistics,
    OutlierDetector,
    ErrorAnalyzer,
    LabVisualizer
)
from lab_analyzer.utils import generate_sample_soil_data, print_summary_table

def main():
    """Run the soil analysis example."""

    print("=" * 70)
    print("LAB EXPERIMENT ANALYZER - Soil Analysis Example")
    print("=" * 70)

    # Step 1: Generate or load sample data
    print("\n[1/7] Generating sample soil data...")
    data = generate_sample_soil_data(n_samples=30, locations=['Site A', 'Site B', 'Site C'])

    print(f"      Generated {len(data)} soil samples")
    print(f"      Locations: {data['location'].unique().tolist()}")
    print(f"      Measurements: pH, moisture, organic matter, N-P-K")

    # Save to CSV
    data.to_csv('soil_data.csv', index=False)
    print("      Saved to: soil_data.csv")

    # Step 2: Summary statistics
    print("\n[2/7] Calculating summary statistics...")
    stats = Statistics(data)

    # Overall statistics for pH
    ph_stats = stats.describe('pH')
    print(f"\n      pH Statistics:")
    print(f"      Mean: {ph_stats['mean']:.2f}")
    print(f"      Std Dev: {ph_stats['std']:.2f}")
    print(f"      Range: [{ph_stats['min']:.2f}, {ph_stats['max']:.2f}]")
    print(f"      CV: {ph_stats['cv']:.1f}%")

    # Summary table for all numeric variables
    print("\n      Full Summary Table:")
    summary_table = stats.summary_table()
    print(summary_table[['variable', 'mean', 'std', 'min', 'max']].to_string(index=False))

    # Grouped statistics
    print("\n      pH by Location:")
    grouped = stats.grouped_statistics('pH', 'location', 'mean')
    print(grouped.to_string(index=False))

    # Step 3: Detect outliers
    print("\n[3/7] Detecting outliers in pH measurements...")
    detector = OutlierDetector(data)

    # Try multiple methods
    outliers_zscore = detector.zscore('pH', threshold=3.0)
    outliers_iqr = detector.iqr_method('pH', multiplier=1.5)
    outliers_modified = detector.modified_zscore('pH', threshold=3.5)

    print(f"      Z-score method (±3σ): {outliers_zscore.sum()} outliers")
    print(f"      IQR method (1.5×IQR): {outliers_iqr.sum()} outliers")
    print(f"      Modified Z-score (MAD): {outliers_modified.sum()} outliers")

    # Consensus outliers
    consensus = detector.consensus_outliers('pH', min_methods=2)
    print(f"      Consensus (2+ methods agree): {consensus.sum()} outliers")

    if outliers_zscore.any():
        print("\n      Outlier values (Z-score method):")
        outlier_values = detector.get_outlier_values('pH', method='zscore')
        print(outlier_values[['sample_id', 'location', 'pH']].to_string(index=False))

    # Step 4: Error analysis
    print("\n[4/7] Performing error analysis...")
    error_analyzer = ErrorAnalyzer(data)

    # Standard error
    ph_sem = error_analyzer.standard_error('pH')
    print(f"      pH Standard Error: ±{ph_sem:.3f}")

    # Confidence interval
    mean, lower, upper = error_analyzer.confidence_interval('pH', confidence=0.95)
    print(f"      pH 95% CI: {mean:.2f} [{lower:.2f}, {upper:.2f}]")

    # Comprehensive error summary
    error_summary = error_analyzer.error_summary('pH', confidence=0.95)
    print(f"\n      pH Error Summary:")
    print(f"      {error_summary['formatted']}")
    print(f"      Coefficient of Variation: {error_summary['cv']:.1f}%")

    # Error propagation example
    print("\n      Error Propagation Example:")
    print("      Adding two measurements: 6.5±0.1 + 7.0±0.2")
    result, uncertainty = error_analyzer.propagate_addition(
        values=[6.5, 7.0],
        uncertainties=[0.1, 0.2]
    )
    print(f"      Result: {result:.2f} ± {uncertainty:.2f}")

    # Step 5: Visualizations
    print("\n[5/7] Creating visualizations...")
    viz = LabVisualizer()

    # Distribution plot with outliers
    print("      - Distribution plot with outliers")
    viz.plot_distribution(
        data['pH'],
        outliers=outliers_zscore,
        title='Soil pH Distribution',
        xlabel='pH'
    )

    # Box plot by location
    print("      - Box plot comparing locations")
    viz.plot_boxplot(
        data,
        column='pH',
        group_by='location',
        title='pH Distribution by Location'
    )

    # Scatter plot: pH vs organic matter
    print("      - Scatter plot: pH vs Organic Matter")
    viz.plot_scatter_with_error(
        data['organic_matter_percent'],
        data['pH'],
        title='Soil pH vs Organic Matter',
        xlabel='Organic Matter (%)',
        ylabel='pH',
        regression=True
    )

    # Comparison bar chart
    print("      - Comparison bar chart for nutrients")
    viz.plot_comparison_bars(
        data,
        groups='location',
        measure='nitrogen_ppm',
        title='Nitrogen Content by Location',
        ylabel='Nitrogen (ppm)'
    )

    # Q-Q plot to check normality
    print("      - Q-Q plot for normality check")
    viz.plot_qq(data['pH'], title='Q-Q Plot: pH Normality Check')

    # Correlation heatmap
    print("      - Correlation heatmap")
    viz.plot_correlation_heatmap(
        data,
        columns=['pH', 'moisture_percent', 'organic_matter_percent',
                'nitrogen_ppm', 'phosphorus_ppm', 'potassium_ppm'],
        title='Soil Parameter Correlations'
    )

    print(f"\n      Created {len(viz.figures)} visualizations")

    # Step 6: Normality testing
    print("\n[6/7] Testing data distributions...")
    normality = stats.normality_test('pH', test='shapiro')
    print(f"      Shapiro-Wilk test for pH:")
    print(f"      Test statistic: {normality['statistic']:.4f}")
    print(f"      P-value: {normality['p_value']:.4f}")
    print(f"      Normally distributed: {normality['is_normal']}")

    # Step 7: Export results
    print("\n[7/7] Exporting results...")

    # Save summary statistics
    summary_table.to_csv('soil_summary_statistics.csv', index=False)
    print("      [OK] Saved: soil_summary_statistics.csv")

    # Save outlier report
    if outliers_zscore.any():
        outlier_report = detector.get_outlier_summary()
        outlier_report.to_csv('soil_outlier_report.csv', index=False)
        print("      [OK] Saved: soil_outlier_report.csv")

    # Save visualizations
    viz.save_all_figures(directory='.', prefix='soil_plot', format='png', dpi=300)

    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE!")
    print("=" * 70)
    print("\nGenerated files:")
    print("  - soil_data.csv (sample data)")
    print("  - soil_summary_statistics.csv (statistical summary)")
    print("  - soil_outlier_report.csv (outlier analysis)")
    print("  - soil_plot_*.png (6 visualization charts)")
    print("\nKey Findings:")
    print(f"  - Average pH: {ph_stats['mean']:.2f} ± {ph_stats['std']:.2f}")
    print(f"  - {outliers_zscore.sum()} outliers detected")
    print(f"  - pH is {'normally' if normality['is_normal'] else 'not normally'} distributed (p={normality['p_value']:.4f})")
    print("\n")

    # Show plots
    viz.show_all()


if __name__ == "__main__":
    main()
