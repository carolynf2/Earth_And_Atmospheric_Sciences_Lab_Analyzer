"""
Data Loader Module
==================

Load and validate laboratory experiment data from CSV or Excel files.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Union, List, Dict
import warnings


class LabData:
    """
    Load and manage laboratory experiment data.

    Handles CSV and Excel files with automatic validation,
    units management, and metadata extraction.
    """

    def __init__(self):
        """Initialize the LabData loader."""
        self.data = None
        self.metadata = {}
        self.units = {}
        self.file_path = None

    @classmethod
    def load(
        cls,
        file_path: Union[str, Path],
        sheet_name: Optional[Union[str, int]] = 0,
        units_row: Optional[int] = None,
        metadata_rows: Optional[List[int]] = None,
        **kwargs
    ) -> pd.DataFrame:
        """
        Load lab data from CSV or Excel file.

        Parameters
        ----------
        file_path : str or Path
            Path to the data file
        sheet_name : str or int, optional
            For Excel files, which sheet to load (default: 0)
        units_row : int, optional
            Row number containing units (will be extracted to metadata)
        metadata_rows : List[int], optional
            Row numbers containing metadata (will be extracted)
        **kwargs
            Additional arguments passed to pandas read functions

        Returns
        -------
        pd.DataFrame
            Loaded lab data

        Raises
        ------
        FileNotFoundError
            If the file doesn't exist
        ValueError
            If the file format is not supported

        Examples
        --------
        >>> data = LabData.load('soil_ph.csv')
        >>> data = LabData.load('titration.xlsx', units_row=1)
        """
        instance = cls()
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        instance.file_path = file_path
        suffix = file_path.suffix.lower()

        # Load based on file type
        if suffix == '.csv':
            instance.data = pd.read_csv(file_path, **kwargs)
        elif suffix in ['.xlsx', '.xls', '.xlsm']:
            instance.data = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

        # Extract units if specified
        if units_row is not None:
            instance._extract_units(units_row)

        # Extract metadata if specified
        if metadata_rows:
            instance._extract_metadata(metadata_rows)

        # Validate data
        instance._validate_data()

        return instance.data

    def _extract_units(self, units_row: int):
        """
        Extract units from a specific row.

        Parameters
        ----------
        units_row : int
            Row index containing units
        """
        if units_row < len(self.data):
            units_data = self.data.iloc[units_row]
            for col, unit in zip(self.data.columns, units_data):
                if pd.notna(unit) and str(unit).strip():
                    self.units[col] = str(unit).strip()

            # Remove units row from data
            self.data = self.data.drop(units_row).reset_index(drop=True)

    def _extract_metadata(self, metadata_rows: List[int]):
        """
        Extract metadata from specific rows.

        Parameters
        ----------
        metadata_rows : List[int]
            Row indices containing metadata
        """
        for row_idx in metadata_rows:
            if row_idx < len(self.data):
                row_data = self.data.iloc[row_idx]
                self.metadata[f'row_{row_idx}'] = row_data.to_dict()

        # Remove metadata rows from data
        self.data = self.data.drop(metadata_rows).reset_index(drop=True)

    def _validate_data(self):
        """
        Validate the loaded data.

        Checks for:
        - Empty dataframe
        - Numeric columns for measurements
        - Reasonable value ranges
        """
        if self.data.empty:
            raise ValueError("Loaded data is empty")

        # Check for numeric columns
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) == 0:
            warnings.warn("No numeric columns found in data")

        # Check for inf/nan ratios
        for col in numeric_cols:
            inf_count = np.isinf(self.data[col]).sum()
            if inf_count > 0:
                warnings.warn(f"Column '{col}' contains {inf_count} infinite values")

            nan_ratio = self.data[col].isna().sum() / len(self.data)
            if nan_ratio > 0.5:
                warnings.warn(f"Column '{col}' is more than 50% missing values")

    def get_numeric_columns(self) -> List[str]:
        """
        Get list of numeric column names.

        Returns
        -------
        List[str]
            List of numeric column names
        """
        if self.data is None:
            return []
        return self.data.select_dtypes(include=[np.number]).columns.tolist()

    def get_categorical_columns(self) -> List[str]:
        """
        Get list of categorical column names.

        Returns
        -------
        List[str]
            List of categorical column names
        """
        if self.data is None:
            return []
        return self.data.select_dtypes(include=['object', 'category']).columns.tolist()

    def get_column_info(self, column: str) -> Dict:
        """
        Get information about a specific column.

        Parameters
        ----------
        column : str
            Column name

        Returns
        -------
        Dict
            Dictionary with column information
        """
        if self.data is None or column not in self.data.columns:
            return {}

        col_data = self.data[column]

        info = {
            'name': column,
            'dtype': str(col_data.dtype),
            'count': col_data.count(),
            'missing': col_data.isna().sum(),
            'missing_percent': (col_data.isna().sum() / len(col_data)) * 100,
        }

        if column in self.units:
            info['unit'] = self.units[column]

        if pd.api.types.is_numeric_dtype(col_data):
            info.update({
                'min': col_data.min(),
                'max': col_data.max(),
                'mean': col_data.mean(),
                'std': col_data.std()
            })
        else:
            info['unique'] = col_data.nunique()
            info['top_values'] = col_data.value_counts().head(5).to_dict()

        return info

    @staticmethod
    def create_from_dict(data_dict: Dict[str, List], units: Optional[Dict[str, str]] = None) -> pd.DataFrame:
        """
        Create LabData from a dictionary.

        Parameters
        ----------
        data_dict : Dict[str, List]
            Dictionary mapping column names to values
        units : Dict[str, str], optional
            Dictionary mapping column names to units

        Returns
        -------
        pd.DataFrame
            Created dataframe

        Examples
        --------
        >>> data = LabData.create_from_dict({
        ...     'pH': [7.2, 7.4, 7.1],
        ...     'temperature': [25.0, 25.5, 24.8]
        ... }, units={'temperature': '°C'})
        """
        instance = LabData()
        instance.data = pd.DataFrame(data_dict)

        if units:
            instance.units = units

        instance._validate_data()

        return instance.data

    @staticmethod
    def create_replicates(
        values: List[float],
        measurement_name: str,
        replicate_ids: Optional[List[str]] = None,
        conditions: Optional[Dict[str, any]] = None
    ) -> pd.DataFrame:
        """
        Create a dataset from replicate measurements.

        Parameters
        ----------
        values : List[float]
            Measurement values
        measurement_name : str
            Name of the measurement
        replicate_ids : List[str], optional
            Identifiers for each replicate
        conditions : Dict[str, any], optional
            Additional condition columns (same for all replicates)

        Returns
        -------
        pd.DataFrame
            Dataframe with replicates

        Examples
        --------
        >>> data = LabData.create_replicates(
        ...     [7.2, 7.4, 7.1, 7.3],
        ...     measurement_name='pH',
        ...     conditions={'temperature': 25, 'location': 'Site A'}
        ... )
        """
        n = len(values)

        if replicate_ids is None:
            replicate_ids = [f'Rep_{i+1}' for i in range(n)]

        data_dict = {
            'replicate_id': replicate_ids,
            measurement_name: values
        }

        if conditions:
            for key, value in conditions.items():
                data_dict[key] = [value] * n

        return pd.DataFrame(data_dict)

    def add_calculated_column(
        self,
        column_name: str,
        formula: callable,
        unit: Optional[str] = None
    ):
        """
        Add a calculated column based on existing columns.

        Parameters
        ----------
        column_name : str
            Name for the new column
        formula : callable
            Function that takes the dataframe and returns calculated values
        unit : str, optional
            Unit for the new column

        Examples
        --------
        >>> data.add_calculated_column(
        ...     'pH_normalized',
        ...     lambda df: (df['pH'] - df['pH'].mean()) / df['pH'].std()
        ... )
        """
        if self.data is None:
            raise ValueError("No data loaded")

        self.data[column_name] = formula(self.data)

        if unit:
            self.units[column_name] = unit

    def __repr__(self) -> str:
        """String representation of the LabData."""
        if self.data is None:
            return "LabData(no data loaded)"

        return f"LabData(file='{self.file_path}', shape={self.data.shape}, columns={len(self.data.columns)})"
