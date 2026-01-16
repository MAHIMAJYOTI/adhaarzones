"""
Quick data exploration script to understand the dataset structure.
Run this to get an overview of the data before running the full pipeline.
"""

import pandas as pd
import glob
import os

def explore_dataset(dataset_name, data_dir):
    """Explore a specific dataset."""
    print(f"\n{'='*60}")
    print(f"Exploring {dataset_name.upper()} Dataset")
    print(f"{'='*60}")
    
    # Find all CSV files
    pattern = os.path.join(data_dir, '**', '*.csv')
    files = glob.glob(pattern, recursive=True)
    print(f"\nFound {len(files)} CSV files")
    
    if not files:
        print(f"No files found in {data_dir}")
        return None
    
    # Read first file to understand structure
    print(f"\nReading sample from: {os.path.basename(files[0])}")
    df_sample = pd.read_csv(files[0], nrows=1000)
    
    print(f"\nSample Shape: {df_sample.shape}")
    print(f"\nColumns: {list(df_sample.columns)}")
    print(f"\nData Types:")
    print(df_sample.dtypes)
    
    print(f"\nFirst 5 rows:")
    print(df_sample.head())
    
    print(f"\nBasic Statistics:")
    numeric_cols = df_sample.select_dtypes(include=['int64', 'float64']).columns
    if len(numeric_cols) > 0:
        print(df_sample[numeric_cols].describe())
    
    # Check date range if date column exists
    if 'date' in df_sample.columns:
        df_sample['date'] = pd.to_datetime(df_sample['date'], format='%d-%m-%Y', errors='coerce')
        print(f"\nDate Range: {df_sample['date'].min()} to {df_sample['date'].max()}")
        print(f"Unique dates: {df_sample['date'].nunique()}")
    
    # Check geography
    if 'state' in df_sample.columns:
        print(f"\nUnique States: {df_sample['state'].nunique()}")
        print(f"Top 5 States by record count:")
        print(df_sample['state'].value_counts().head())
    
    if 'district' in df_sample.columns:
        print(f"\nUnique Districts: {df_sample['district'].nunique()}")
        print(f"Top 5 Districts by record count:")
        print(df_sample['district'].value_counts().head())
    
    # Try to get total row count across all files (sample)
    total_rows = 0
    for f in files[:3]:  # Sample first 3 files
        try:
            df_temp = pd.read_csv(f)
            total_rows += len(df_temp)
        except:
            pass
    
    print(f"\nApproximate total rows (first 3 files): {total_rows:,}")
    if len(files) > 3:
        print(f"Estimated total rows (all files): ~{total_rows * len(files) // 3:,}")
    
    return df_sample

if __name__ == "__main__":
    # Get base directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_base = os.path.join(base_dir, 'data')
    
    # Explore each dataset
    datasets = {
        'enrolment': os.path.join(data_base, 'enrolment'),
        'demographic': os.path.join(data_base, 'demographic'),
        'biometric': os.path.join(data_base, 'biometric')
    }
    
    results = {}
    for name, path in datasets.items():
        if os.path.exists(path):
            results[name] = explore_dataset(name, path)
        else:
            print(f"\nWarning: {path} does not exist. Run the loader first.")
    
    print(f"\n{'='*60}")
    print("Data Exploration Complete")
    print(f"{'='*60}")







