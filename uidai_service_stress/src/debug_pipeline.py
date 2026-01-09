import os
import sys
import pandas as pd

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.loader import extract_zip, load_dataset, get_data_paths
from src.preprocessing import clean_column_names, parse_dates, standardize_geography

def debug_columns():
    paths = get_data_paths()
    for key in ['enrolment', 'demographic', 'biometric']:
        print(f"\n--- DEBUGGING {key.upper()} ---")
        df = load_dataset(paths['output_dirs'][key], key)
        if df.empty:
            print("DataFrame is empty!")
            continue
            
        print("First 5 raw columns:", df.columns.tolist()[:5])
        
        df = clean_column_names(df)
        print("First 5 clean columns:", df.columns.tolist()[:5])
        
        df = parse_dates(df)
        print("Columns after parse_dates:", df.columns.tolist()[:5])
        
        if 'date' not in df.columns:
            print("CRITICAL: 'date' column MISSING!")
        else:
            print("'date' column found.")
            
        # Check standard geography
        df = standardize_geography(df)
        if 'state' not in df.columns or 'district' not in df.columns:
             print("CRITICAL: 'state' or 'district' MISSING!")

if __name__ == "__main__":
    debug_columns()
