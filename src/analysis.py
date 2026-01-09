import pandas as pd
import numpy as np

def compute_z_scores(df, col='service_stress_ratio'):
    """
    Computes Z-score for the specified column.
    """
    mean_val = df[col].mean()
    std_val = df[col].std()
    
    if std_val == 0:
        df['stress_z_score'] = 0
    else:
        df['stress_z_score'] = (df[col] - mean_val) / std_val
        
    return df

def assign_stress_labels(df, z_col='stress_z_score'):
    """
    Assigns stress labels based on Z-score:
    Low: Z < 0
    Moderate: 0 <= Z <= 1
    High: Z > 1
    """
    conditions = [
        (df[z_col] < 0),
        (df[z_col] >= 0) & (df[z_col] <= 1),
        (df[z_col] > 1)
    ]
    choices = ['Low Stress', 'Moderate Stress', 'High Stress']
    
    # We use numeric codes for modeling: 0=Low, 1=Moderate, 2=High
    # Or strict labels. Using labels for display, codes for model if needed.
    # Let's create both.
    
    df['stress_category'] = np.select(conditions, choices, default='Unknown')
    
    # Map to integer for ML
    label_map = {'Low Stress': 0, 'Moderate Stress': 1, 'High Stress': 2}
    df['stress_label'] = df['stress_category'].map(label_map)
    
    return df

def compute_district_statistics(df):
    """
    Computes district-level aggregated statistics.
    Returns a summary DataFrame with district-level metrics.
    """
    district_stats = df.groupby(['state', 'district']).agg({
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum',
        'service_stress_ratio': 'mean',
        'stress_z_score': 'mean',
        'stress_category': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown'
    }).reset_index()
    
    # Recompute stress ratio at district level for accuracy
    district_stats['district_stress_ratio'] = (
        district_stats['total_demographic_updates'] + district_stats['total_biometric_updates']
    ) / (district_stats['total_enrolments'] + 1)
    
    # Sort by stress ratio
    district_stats = district_stats.sort_values('district_stress_ratio', ascending=False)
    
    return district_stats

def run_analysis(df):
    """Wrapper for analysis steps."""
    df = compute_z_scores(df)
    df = assign_stress_labels(df)
    return df
