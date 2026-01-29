"""
Data Utilities for Expense Tracker
Provides helper functions to handle common data type issues
"""

import pandas as pd
from typing import Optional

def ensure_date_column_is_string(df: pd.DataFrame, date_column: str = 'date') -> pd.DataFrame:
    """
    Ensure date column is string type to avoid .str accessor issues
    
    Args:
        df: DataFrame to process
        date_column: Name of the date column (default: 'date')
    
    Returns:
        DataFrame with date column converted to string
    """
    if not df.empty and date_column in df.columns:
        df[date_column] = df[date_column].astype(str)
    return df

def safe_string_access(df: pd.DataFrame, column: str, method: str, *args, **kwargs):
    """
    Safely apply string methods to a DataFrame column
    
    Args:
        df: DataFrame to process
        column: Column name
        method: String method to apply (e.g., 'startswith', 'contains')
        *args, **kwargs: Arguments for the string method
    
    Returns:
        Boolean Series result
    """
    # Ensure column is string type
    df = ensure_date_column_is_string(df, column)
    
    # Apply the string method
    string_series = df[column].str
    method_func = getattr(string_series, method)
    return method_func(*args, **kwargs)

def filter_by_month(df: pd.DataFrame, month_str: str, date_column: str = 'date') -> pd.DataFrame:
    """
    Filter DataFrame by month using safe string access
    
    Args:
        df: DataFrame to filter
        month_str: Month string in format 'YYYY-MM'
        date_column: Name of the date column
    
    Returns:
        Filtered DataFrame
    """
    # Ensure date column is string
    df = ensure_date_column_is_string(df, date_column)
    
    # Filter by month
    return df[df[date_column].str.startswith(month_str)]

def get_monthly_expenses(df: pd.DataFrame, month_str: str, amount_column: str = 'amount', date_column: str = 'date') -> float:
    """
    Get total monthly expenses safely
    
    Args:
        df: DataFrame containing expenses
        month_str: Month string in format 'YYYY-MM'
        amount_column: Name of the amount column
        date_column: Name of the date column
    
    Returns:
        Total amount for the month
    """
    monthly_df = filter_by_month(df, month_str, date_column)
    return monthly_df[amount_column].sum() if not monthly_df.empty else 0.0
