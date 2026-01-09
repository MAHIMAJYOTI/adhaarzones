import sys
import os
import pandas as pd
import traceback

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src import preprocessing

# Monkey patch aggregate_to_district to debug
original_agg = preprocessing.aggregate_to_district

def debug_agg(df, metric_cols):
    print(f"DEBUG_AGG: Columns before dropna: {df.columns.tolist()}")
    try:
        return original_agg(df, metric_cols)
    except Exception as e:
        print(f"DEBUG_AGG: Exception {e}")
        print(f"DEBUG_AGG: Columns: {df.columns.tolist()}")
        traceback.print_exc()
        sys.exit(1)

preprocessing.aggregate_to_district = debug_agg

from src.run_pipeline import main

if __name__ == "__main__":
    with open("internal_log.txt", "w") as f:
        sys.stdout = f
        sys.stderr = f
        try:
            main()
        except Exception as e:
            print(f"MAIN CRASH: {e}")
            traceback.print_exc()
            sys.exit(1)
