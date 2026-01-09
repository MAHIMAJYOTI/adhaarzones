import pandas as pd
import numpy as np

def clean_column_names(df):
    """Standardizes column names to lowercase and underscores."""
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')
    return df

def find_date_column(df):
    """Attempts to identify the date column."""
    if 'date' in df.columns:
        return 'date'
    # Look for columns containing 'date'
    candidates = [c for c in df.columns if 'date' in c]
    if candidates:
        return candidates[0]
    return None

def parse_dates(df):
    """Parses the date column. Handles DD-MM-YYYY format."""
    date_col = find_date_column(df)
    if date_col:
        # Standardize name to 'date'
        df = df.rename(columns={date_col: 'date'})
        df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
    else:
        # Create dummy date if missing? Or warn.
        print(f"WARNING: No date column found. Columns: {df.columns.tolist()}")
    return df

def standardize_geography(df):
    """
    Standardizes state and district names.
    - Uppercase keys
    - Strip whitespace
    """
    for col in ['state', 'district']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.upper()
    return df

def aggregate_to_district(df, metric_cols):
    """
    Aggregates data to State-District-Date level.
    """
    group_cols = ['date', 'state', 'district']
    # Ensure metric columns are numeric
    present_metrics = []
    for col in metric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            present_metrics.append(col)
    
    # If no metrics found, try to find age-related columns
    if not present_metrics:
        # Look for any columns that might be age buckets
        age_cols = [c for c in df.columns if 'age' in c.lower() and c not in group_cols]
        for col in age_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            present_metrics.append(col)
    
    if not present_metrics:
        print(f"Warning: No metric columns found. Available columns: {df.columns.tolist()}")
        return pd.DataFrame()
    
    # Filter valid dates and geography
    df = df.dropna(subset=group_cols)
    
    # Group and sum
    agg_df = df.groupby(group_cols)[present_metrics].sum().reset_index()
    return agg_df

def preprocess_packet(df, metric_cols):
    """Full preprocessing pipeline for a single dataset type."""
    print(f"DEBUG: preprocess_packet start. Cols: {list(df.columns[:5])}")
    df = clean_column_names(df)
    print(f"DEBUG: after clean_column_names. Cols: {list(df.columns[:5])}")
    df = parse_dates(df)
    print(f"DEBUG: after parse_dates. Cols: {list(df.columns[:5])}")
    df = standardize_geography(df)
    
    # Identify actual metric columns present after cleaning

    # (Handling name variations like 'age_0_5' v.s 'age_0_5_years')
    present_metrics = [c for c in metric_cols if c in df.columns]
    
    if not present_metrics:
        # Try fuzzy matching/renaming if standard names are missing?
        # For now, let's assume our aggressive cleaning worked or print a warning
        print(f"Warning: Expected metrics {metric_cols} not found. Found: {df.columns.tolist()}")
        return pd.DataFrame() # Return empty or handle error
        
    return aggregate_to_district(df, present_metrics)
