import pandas as pd
import numpy as np

def compute_totals(df):
    """
    Computes total enrolments, demographic updates, and biometric updates.
    Handles actual column names from the datasets.
    """
    # Enrolment columns: age_0_5, age_5_17, age_18_greater
    enrol_cols = [c for c in df.columns if c in ['age_0_5', 'age_5_17', 'age_18_greater']]
    
    # Demographic columns: demo_age_5_17, demo_age_17_ (truncated, likely demo_age_17_plus)
    # Also handle any column starting with demo_ and containing age
    demo_cols = [c for c in df.columns if c.startswith('demo_') and 'age' in c]
    
    # Biometric columns: bio_age_5_17, bio_age_17_ (truncated, likely bio_age_17_plus)
    # Also handle any column starting with bio_ and containing age
    bio_cols = [c for c in df.columns if c.startswith('bio_') and 'age' in c]
    
    # Compute totals, defaulting to 0 if no columns found
    if enrol_cols:
        df['total_enrolments'] = df[enrol_cols].sum(axis=1)
    else:
        df['total_enrolments'] = 0
        print("Warning: No enrolment columns found")
    
    if demo_cols:
        df['total_demographic_updates'] = df[demo_cols].sum(axis=1)
    else:
        df['total_demographic_updates'] = 0
        print("Warning: No demographic update columns found")
    
    if bio_cols:
        df['total_biometric_updates'] = df[bio_cols].sum(axis=1)
    else:
        df['total_biometric_updates'] = 0
        print("Warning: No biometric update columns found")
    
    return df

def compute_stress_metrics(df):
    """
    Computes service stress ratio:
    (demographic + biometric) / (enrolments + 1)
    """
    df['service_stress_ratio'] = (
        df['total_demographic_updates'] + df['total_biometric_updates']
    ) / (df['total_enrolments'] + 1)
    
    return df

def add_rolling_averages(df, window=3):
    """
    Optional: Adds rolling averages if temporal analysis is needed.
    """
    df = df.sort_values(['state', 'district', 'date'])
    # Rolling over date within each district
    pass # implementation if needed, skipped for now to keep it simple as requested
    return df

def create_features(df):
    """Wrapper for feature engineering pipeline."""
    df = compute_totals(df)
    df = compute_stress_metrics(df)
    return df
