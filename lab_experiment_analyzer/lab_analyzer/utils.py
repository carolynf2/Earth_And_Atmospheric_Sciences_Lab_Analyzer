"""
Utility Functions Module
=========================

Helper functions for laboratory data analysis.
"""

import pandas as pd
import numpy as np
from typing import Optional, Union, List, Dict


def generate_sample_soil_data(
    n_samples: int = 30,
    locations: List[str] = None,
    seed: int = 42
) -> pd.DataFrame:
    """
    Generate synthetic soil analysis data.

    Parameters
    ----------
    n_samples : int, default=30
        Number of samples to generate
    locations : List[str], optional
        Sample locations
    seed : int, default=42
        Random seed

    Returns
    -------
    pd.DataFrame
        Synthetic soil data

    Examples
    --------
    >>> data = generate_sample_soil_data(n_samples=30)
    """
    np.random.seed(seed)

    if locations is None:
        locations = ['Site A', 'Site B', 'Site C']

    data = {
        'sample_id': [f'SOIL_{i+1:03d}' for i in range(n_samples)],
        'location': np.random.choice(locations, n_samples),
        'pH': np.random.normal(6.5, 0.5, n_samples),
        'moisture_percent': np.random.normal(25, 5, n_samples),
        'organic_matter_percent': np.random.normal(4.0, 1.0, n_samples),
        'nitrogen_ppm': np.random.normal(150, 30, n_samples),
        'phosphorus_ppm': np.random.normal(45, 10, n_samples),
        'potassium_ppm': np.random.normal(180, 35, n_samples),
    }

    df = pd.DataFrame(data)

    # Add some outliers (5%)
    n_outliers = max(1, int(n_samples * 0.05))
    outlier_indices = np.random.choice(df.index, n_outliers, replace=False)
    df.loc[outlier_indices, 'pH'] *= np.random.choice([0.7, 1.4], n_outliers)

    return df


def generate_sample_weather_data(
    n_days: int = 365,
    start_date: str = '2023-01-01',
    seed: int = 42
) -> pd.DataFrame:
    """
    Generate synthetic weather measurement data.

    Parameters
    ----------
    n_days : int, default=365
        Number of days
    start_date : str, default='2023-01-01'
        Start date
    seed : int, default=42
        Random seed

    Returns
    -------
    pd.DataFrame
        Synthetic weather data

    Examples
    --------
    >>> data = generate_sample_weather_data(n_days=90)
    """
    np.random.seed(seed)

    dates = pd.date_range(start=start_date, periods=n_days, freq='D')

    # Temperature with seasonal variation
    day_of_year = np.arange(n_days)
    seasonal_temp = 20 + 15 * np.sin(2 * np.pi * day_of_year / 365 - np.pi/2)
    daily_variation = np.random.normal(0, 3, n_days)
    temperature = seasonal_temp + daily_variation

    data = {
        'date': dates,
        'temperature_C': temperature,
        'pressure_hPa': np.random.normal(1013, 10, n_days),
        'humidity_percent': np.random.normal(65, 15, n_days),
        'wind_speed_ms': np.abs(np.random.normal(5, 3, n_days)),
        'precipitation_mm': np.abs(np.random.exponential(2, n_days)),
    }

    return pd.DataFrame(data)


def generate_sample_titration_data(
    n_trials: int = 5,
    true_concentration: float = 0.1,
    seed: int = 42
) -> pd.DataFrame:
    """
    Generate synthetic titration data.

    Parameters
    ----------
    n_trials : int, default=5
        Number of replicate trials
    true_concentration : float, default=0.1
        True concentration (M)
    seed : int, default=42
        Random seed

    Returns
    -------
    pd.DataFrame
        Synthetic titration data

    Examples
    --------
    >>> data = generate_sample_titration_data(n_trials=5)
    """
    np.random.seed(seed)

    # Simulate titration volumes with some experimental error
    volumes_ml = np.random.normal(true_concentration * 100, 0.5, n_trials)

    data = {
        'trial': [f'Trial {i+1}' for i in range(n_trials)],
        'initial_volume_ml': np.random.normal(0.0, 0.05, n_trials),
        'final_volume_ml': volumes_ml,
        'titrant_volume_ml': volumes_ml,
        'calculated_concentration_M': volumes_ml / 100,
    }

    return pd.DataFrame(data)


def format_scientific(
    value: float,
    precision: int = 3,
    use_si: bool = True
) -> str:
    """
    Format number in scientific notation or with SI prefix.

    Parameters
    ----------
    value : float
        Value to format
    precision : int, default=3
        Number of significant figures
    use_si : bool, default=True
        Use SI prefixes (k, M, m, μ) instead of scientific notation

    Returns
    -------
    str
        Formatted string

    Examples
    --------
    >>> format_scientific(0.000123, precision=3)
    '123 μ'
    >>> format_scientific(1500000, precision=2)
    '1.5 M'
    """
    if value == 0:
        return '0'

    if not use_si:
        return f'{value:.{precision}e}'

    # SI prefixes
    prefixes = {
        12: 'T', 9: 'G', 6: 'M', 3: 'k',
        0: '', -3: 'm', -6: 'μ', -9: 'n', -12: 'p'
    }

    exponent = int(np.floor(np.log10(abs(value)) / 3) * 3)
    exponent = max(-12, min(12, exponent))  # Clamp to available prefixes

    mantissa = value / (10 ** exponent)
    prefix = prefixes.get(exponent, '')

    return f'{mantissa:.{precision}g} {prefix}'.strip()


def calculate_dilution(
    concentration_initial: float,
    volume_initial: float,
    volume_final: float
) -> float:
    """
    Calculate final concentration after dilution.

    C1 × V1 = C2 × V2

    Parameters
    ----------
    concentration_initial : float
        Initial concentration
    volume_initial : float
        Initial volume
    volume_final : float
        Final volume after dilution

    Returns
    -------
    float
        Final concentration

    Examples
    --------
    >>> # Dilute 10 mL of 0.5 M solution to 50 mL
    >>> final_conc = calculate_dilution(0.5, 10, 50)
    >>> print(f"Final concentration: {final_conc} M")
    """
    if volume_final <= 0:
        raise ValueError("Final volume must be positive")

    return (concentration_initial * volume_initial) / volume_final


def calculate_molarity(
    mass_g: float,
    molecular_weight_g_mol: float,
    volume_L: float
) -> float:
    """
    Calculate molarity from mass and volume.

    Molarity = moles / volume (L)
    moles = mass (g) / MW (g/mol)

    Parameters
    ----------
    mass_g : float
        Mass of solute in grams
    molecular_weight_g_mol : float
        Molecular weight in g/mol
    volume_L : float
        Volume of solution in liters

    Returns
    -------
    float
        Molarity (mol/L)

    Examples
    --------
    >>> # Dissolve 5.85 g NaCl (MW=58.5) in 100 mL
    >>> molarity = calculate_molarity(5.85, 58.5, 0.1)
    >>> print(f"Molarity: {molarity} M")
    """
    if volume_L <= 0:
        raise ValueError("Volume must be positive")
    if molecular_weight_g_mol <= 0:
        raise ValueError("Molecular weight must be positive")

    moles = mass_g / molecular_weight_g_mol
    return moles / volume_L


def round_to_sig_figs(
    value: float,
    sig_figs: int
) -> float:
    """
    Round to specified number of significant figures.

    Parameters
    ----------
    value : float
        Value to round
    sig_figs : int
        Number of significant figures

    Returns
    -------
    float
        Rounded value

    Examples
    --------
    >>> round_to_sig_figs(0.012345, 3)
    0.0123
    >>> round_to_sig_figs(1234.5, 3)
    1230.0
    """
    if value == 0:
        return 0

    return round(value, -int(np.floor(np.log10(abs(value)))) + (sig_figs - 1))


def validate_ph(value: float) -> bool:
    """
    Validate pH value is in reasonable range.

    Parameters
    ----------
    value : float
        pH value

    Returns
    -------
    bool
        True if valid (0-14 range)

    Examples
    --------
    >>> validate_ph(7.2)
    True
    >>> validate_ph(15.0)
    False
    """
    return 0 <= value <= 14


def convert_temperature(
    value: float,
    from_unit: str,
    to_unit: str
) -> float:
    """
    Convert temperature between units.

    Parameters
    ----------
    value : float
        Temperature value
    from_unit : str
        Source unit ('C', 'F', 'K')
    to_unit : str
        Target unit ('C', 'F', 'K')

    Returns
    -------
    float
        Converted temperature

    Examples
    --------
    >>> convert_temperature(25, 'C', 'F')
    77.0
    >>> convert_temperature(298.15, 'K', 'C')
    25.0
    """
    from_unit = from_unit.upper()
    to_unit = to_unit.upper()

    # Convert to Celsius first
    if from_unit == 'C':
        celsius = value
    elif from_unit == 'F':
        celsius = (value - 32) * 5/9
    elif from_unit == 'K':
        celsius = value - 273.15
    else:
        raise ValueError(f"Unknown unit: {from_unit}")

    # Convert from Celsius to target
    if to_unit == 'C':
        return celsius
    elif to_unit == 'F':
        return celsius * 9/5 + 32
    elif to_unit == 'K':
        return celsius + 273.15
    else:
        raise ValueError(f"Unknown unit: {to_unit}")


def print_summary_table(
    data: pd.DataFrame,
    title: str = "Data Summary"
):
    """
    Print a formatted summary table.

    Parameters
    ----------
    data : pd.DataFrame
        Data to summarize
    title : str, default="Data Summary"
        Table title
    """
    print("=" * 70)
    print(title.center(70))
    print("=" * 70)

    # Get numeric columns
    numeric_cols = data.select_dtypes(include=[np.number]).columns

    if len(numeric_cols) == 0:
        print("No numeric columns found")
        return

    summary = data[numeric_cols].describe().T

    # Print with nice formatting
    print(f"\n{'Variable':<20} {'Count':<8} {'Mean':<12} {'Std':<12} {'Min':<12} {'Max':<12}")
    print("-" * 70)

    for idx, row in summary.iterrows():
        print(f"{idx:<20} {row['count']:<8.0f} {row['mean']:<12.3f} "
              f"{row['std']:<12.3f} {row['min']:<12.3f} {row['max']:<12.3f}")

    print("=" * 70)
