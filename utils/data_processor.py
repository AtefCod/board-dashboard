"""
Data processing utilities for loading and aggregating CSV and Excel files.
Optimized for construction project cash flow analysis.
"""

import pandas as pd
import io
import os
from pathlib import Path


def load_and_process_csvs(uploaded_files):
    """
    Load and process multiple CSV or Excel files, concatenating them into a master dataframe.
    Specifically handles "Details By Project, Prime Contr.csv" format.
    
    Args:
        uploaded_files: List of uploaded file objects from Streamlit
        
    Returns:
        pandas.DataFrame: Aggregated data from all files
    """
    all_data = []
    
    for file in uploaded_files:
        try:
            # Read file based on extension
            if file.name.endswith('.csv'):
                df = pd.read_csv(file)
            elif file.name.endswith(('.xlsx', '.xls')):
                # Read Excel file
                df = pd.read_excel(file)
            else:
                continue
            
            # Extract project ID from filename if available
            # Pattern: "Cash Flow Analysis Overview XXXX.xlsx - Details By Project..."
            project_id = extract_project_id_from_filename(file.name)
            if project_id:
                df['ProjectID'] = project_id
            else:
                # Try to get from Prime Contract # column
                if 'Prime Contract #' in df.columns:
                    df['ProjectID'] = df['Prime Contract #'].str.extract(r'(\d{3,4})')[0]
            
            # Add source file name for tracking
            df['Source_File'] = file.name
            all_data.append(df)
            
        except Exception as e:
            print(f"Error reading file {file.name}: {str(e)}")
            continue
    
    if not all_data:
        raise ValueError("No valid CSV or Excel files found")
    
    # Concatenate all dataframes
    master_df = pd.concat(all_data, ignore_index=True)
    
    # Clean and standardize column names
    master_df.columns = master_df.columns.str.strip()
    
    # Convert numeric columns
    numeric_cols = [col for col in master_df.columns if any(
        keyword in col.lower() for keyword in ['total', 'cost', 'revenue', 'cash', 'budget', 'markup', 'margin', 'invoice']
    )]
    
    for col in numeric_cols:
        if col in master_df.columns:
            master_df[col] = pd.to_numeric(master_df[col], errors='coerce').fillna(0)
    
    return master_df


def extract_project_id_from_filename(filename):
    """
    Extract project ID from filename pattern: 'Cash Flow Analysis Overview XXXX.xlsx - ...'
    
    Args:
        filename (str): File name
        
    Returns:
        str: Project ID or None
    """
    try:
        if "Overview" in filename:
            parts = filename.split("Overview ")
            if len(parts) > 1:
                project_id = parts[1].split(".")[0].strip()
                return project_id
    except:
        pass
    return None


def load_from_local_directory(data_path="./data"):
    """
    Load financial data from a local directory (for daily/weekly refresh).
    Specifically looks for "Details By Project, Prime Contr.csv" files.
    
    Args:
        data_path (str): Path to data directory
        
    Returns:
        pandas.DataFrame: Aggregated financial data
    """
    all_data = []
    
    if not os.path.exists(data_path):
        return pd.DataFrame()
    
    for file in os.listdir(data_path):
        if ("Details By Project" in file or "Details by Project" in file) and file.endswith('.csv'):
            try:
                df = pd.read_csv(os.path.join(data_path, file))
                project_id = extract_project_id_from_filename(file)
                if project_id:
                    df['ProjectID'] = project_id
                all_data.append(df)
            except Exception as e:
                print(f"Error loading {file}: {str(e)}")
                continue
    
    if not all_data:
        return pd.DataFrame()
    
    master_df = pd.concat(all_data, ignore_index=True)
    master_df.columns = master_df.columns.str.strip()
    
    # Convert numeric columns
    numeric_cols = [col for col in master_df.columns if any(
        keyword in col.lower() for keyword in ['total', 'cost', 'revenue', 'cash', 'budget', 'markup', 'margin', 'invoice']
    )]
    
    for col in numeric_cols:
        if col in master_df.columns:
            master_df[col] = pd.to_numeric(master_df[col], errors='coerce').fillna(0)
    
    return master_df


def get_project_summary(df, project_id):
    """
    Get summary statistics for a specific project.
    
    Args:
        df (pandas.DataFrame): Master dataframe
        project_id: Project identifier
        
    Returns:
        dict: Project summary statistics
    """
    project_data = df[df['Prime Contract #'] == project_id]
    
    summary = {
        'project_id': project_id,
        'num_cost_codes': project_data['Job Cost Code Description'].nunique() if 'Job Cost Code Description' in project_data.columns else 0,
        'total_revenue': project_data['Revised Contract Total'].iloc[0] if 'Revised Contract Total' in project_data.columns and len(project_data) > 0 else 0,
        'total_cost': project_data['Cost To Date Total'].sum() if 'Cost To Date Total' in project_data.columns else 0,
        'total_cash_flow': project_data['Cash Flow Total'].sum() if 'Cash Flow Total' in project_data.columns else 0,
    }
    
    return summary


def aggregate_by_category(df, category_column):
    """
    Aggregate data by a specific category column.
    
    Args:
        df (pandas.DataFrame): Master dataframe
        category_column (str): Column name to group by
        
    Returns:
        pandas.DataFrame: Aggregated data
    """
    agg_columns = {}
    
    # Identify numeric columns to sum
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    for col in numeric_cols:
        if 'total' in col.lower() or 'cost' in col.lower() or 'revenue' in col.lower() or 'cash' in col.lower():
            agg_columns[col] = 'sum'
    
    if not agg_columns:
        agg_columns = {col: 'sum' for col in numeric_cols}
    
    return df.groupby(category_column).agg(agg_columns).reset_index()


def filter_by_date_range(df, date_column, start_date, end_date):
    """
    Filter dataframe by date range.
    
    Args:
        df (pandas.DataFrame): Master dataframe
        date_column (str): Column name containing dates
        start_date: Start date
        end_date: End date
        
    Returns:
        pandas.DataFrame: Filtered dataframe
    """
    if date_column not in df.columns:
        return df
    
    df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
    return df[(df[date_column] >= start_date) & (df[date_column] <= end_date)]
