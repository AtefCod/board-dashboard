"""
Validators for CSV and data file structures.
"""

import pandas as pd


REQUIRED_CSV_COLUMNS = {
    'Prime Contract #',
    'Job Cost Code Description',
}

EXPECTED_CSV_COLUMNS = {
    'Prime Contract #',
    'Job Cost Code Description',
    'Revised Contract Total',
    'Cost To Date Total',
    'Cash Flow Total',
}


def validate_csv_structure(df):
    """
    Validate that a CSV has the required column structure.
    
    Args:
        df (pandas.DataFrame): Dataframe to validate
        
    Returns:
        dict: Validation result with 'valid' boolean and 'issues' list
    """
    result = {
        'valid': True,
        'issues': []
    }
    
    # Check for required columns
    df_columns = set(df.columns)
    missing_required = REQUIRED_CSV_COLUMNS - df_columns
    
    if missing_required:
        result['valid'] = False
        result['issues'].append(
            f"Missing required columns: {', '.join(missing_required)}"
        )
    
    # Check for expected columns (warning level)
    missing_expected = EXPECTED_CSV_COLUMNS - df_columns
    if missing_expected:
        result['issues'].append(
            f"Missing expected columns (non-critical): {', '.join(missing_expected)}"
        )
    
    # Check for empty dataframe
    if df.empty:
        result['valid'] = False
        result['issues'].append("CSV file is empty")
    
    # Check numeric columns
    numeric_cols = [col for col in df.columns if any(
        keyword in col.lower() for keyword in ['total', 'cost', 'revenue', 'cash', 'budget']
    )]
    
    for col in numeric_cols:
        try:
            pd.to_numeric(df[col], errors='coerce')
        except Exception as e:
            result['issues'].append(f"Column '{col}' contains non-numeric values: {str(e)}")
    
    return result


def validate_mpp_structure(file_path):
    """
    Validate that an MPP file can be read.
    
    Args:
        file_path: Path to MPP file
        
    Returns:
        dict: Validation result
    """
    result = {
        'valid': True,
        'issues': []
    }
    
    try:
        # Check file extension
        if not str(file_path).lower().endswith('.mpp'):
            result['valid'] = False
            result['issues'].append("File is not an MPP file")
            return result
        
        # File exists
        import os
        if not os.path.exists(file_path):
            result['valid'] = False
            result['issues'].append("File does not exist")
        
    except Exception as e:
        result['valid'] = False
        result['issues'].append(f"Error validating file: {str(e)}")
    
    return result


def validate_data_quality(df):
    """
    Check data quality issues.
    
    Args:
        df (pandas.DataFrame): Dataframe to check
        
    Returns:
        dict: Data quality report
    """
    report = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'missing_values': df.isnull().sum().to_dict(),
        'duplicate_rows': df.duplicated().sum(),
        'warnings': []
    }
    
    # Check for null values in critical columns
    critical_cols = ['Prime Contract #', 'Job Cost Code Description']
    for col in critical_cols:
        if col in df.columns and df[col].isnull().any():
            report['warnings'].append(f"Null values found in {col}")
    
    # Check for negative values in cost columns
    for col in df.columns:
        if 'cost' in col.lower() and (df[col] < 0).any():
            report['warnings'].append(f"Negative values found in {col}")
    
    return report
