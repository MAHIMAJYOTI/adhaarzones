"""
Stress Driver Analysis Module

Purpose: Identify which components (enrolment, demographic updates, biometric updates) 
drive service stress. This helps UIDAI understand WHY stress is happening.

Policy Relevance: Understanding stress drivers enables targeted resource allocation.
For example, if biometric updates drive stress, UIDAI may need to improve biometric
capture quality at enrolment to reduce future update needs.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def compute_stress_correlations(df):
    """
    Compute correlation matrix between stress components.
    
    This metric shows which factors (enrolments, demographic updates, biometric updates)
    are most strongly associated with service stress ratio.
    
    UIDAI Value: Helps identify root causes of stress:
    - High correlation with biometric updates → may indicate quality issues at enrolment
    - High correlation with demographic updates → may indicate data accuracy problems
    - High correlation with enrolments → may indicate capacity constraints
    
    Parameters:
    -----------
    df : pd.DataFrame
        Analytical dataset with total_enrolments, total_demographic_updates,
        total_biometric_updates, and service_stress_ratio columns
    
    Returns:
    --------
    pd.DataFrame : Correlation matrix
    """
    # Select relevant columns for correlation
    correlation_cols = [
        'total_enrolments',
        'total_demographic_updates',
        'total_biometric_updates',
        'service_stress_ratio'
    ]
    
    # Ensure all columns exist
    available_cols = [col for col in correlation_cols if col in df.columns]
    
    if len(available_cols) < 2:
        print("Warning: Insufficient columns for correlation analysis")
        return pd.DataFrame()
    
    # Compute correlation matrix
    corr_matrix = df[available_cols].corr()
    
    return corr_matrix

def interpret_correlations(corr_matrix):
    """
    Generate interpretation text for correlation results.
    
    This helps policy reviewers understand what the correlations mean
    without needing statistical expertise.
    """
    interpretations = []
    
    if 'service_stress_ratio' not in corr_matrix.columns:
        return "Cannot interpret: service_stress_ratio column missing"
    
    stress_corr = corr_matrix['service_stress_ratio']
    
    # Interpret each component's relationship with stress
    if 'total_biometric_updates' in stress_corr.index:
        bio_corr = stress_corr['total_biometric_updates']
        if abs(bio_corr) > 0.5:
            if bio_corr > 0:
                interpretations.append(
                    f"Strong positive correlation ({bio_corr:.2f}) between biometric updates and stress. "
                    "High biometric update activity is strongly associated with service stress. "
                    "This suggests: (1) Biometric quality issues at enrolment requiring corrections, "
                    "(2) Aging biometrics needing refresh, or (3) Infrastructure limitations."
                )
            else:
                interpretations.append(
                    f"Strong negative correlation ({bio_corr:.2f}) between biometric updates and stress. "
                    "This is unexpected and may indicate data quality issues."
                )
    
    if 'total_demographic_updates' in stress_corr.index:
        demo_corr = stress_corr['total_demographic_updates']
        if abs(demo_corr) > 0.5:
            if demo_corr > 0:
                interpretations.append(
                    f"Strong positive correlation ({demo_corr:.2f}) between demographic updates and stress. "
                    "High demographic update activity drives service stress. "
                    "This suggests: (1) Frequent address/name changes, (2) Data entry errors requiring correction, "
                    "or (3) Demographic churn (migration, marriage, etc.)."
                )
    
    if 'total_enrolments' in stress_corr.index:
        enrol_corr = stress_corr['total_enrolments']
        if abs(enrol_corr) > 0.3:
            interpretations.append(
                f"Enrolment volume correlation ({enrol_corr:.2f}) with stress. "
                "This may indicate capacity constraints when enrolment volumes are high."
            )
    
    if not interpretations:
        interpretations.append(
            "Moderate correlations observed. Stress appears to be driven by a combination of factors "
            "rather than a single dominant component."
        )
    
    return "\n\n".join(interpretations)

def plot_correlation_heatmap(corr_matrix, output_dir):
    """
    Generate correlation heatmap visualization.
    
    This visual helps UIDAI officials quickly identify which factors drive stress
    without reading numerical tables.
    
    Parameters:
    -----------
    corr_matrix : pd.DataFrame
        Correlation matrix from compute_stress_correlations
    output_dir : str
        Directory to save the figure
    """
    if corr_matrix.empty:
        print("Warning: Empty correlation matrix, skipping heatmap")
        return
    
    plt.figure(figsize=(10, 8))
    
    # Create heatmap with annotations
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt='.2f',
        cmap='RdYlBu_r',
        center=0,
        square=True,
        linewidths=1,
        cbar_kws={"shrink": 0.8},
        vmin=-1,
        vmax=1
    )
    
    plt.title(
        'Stress Driver Analysis: Correlation Between Service Components\n'
        '(Higher values indicate stronger relationship with service stress)',
        fontsize=14,
        fontweight='bold',
        pad=20
    )
    plt.tight_layout()
    
    # Save figure
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    os.makedirs(figures_dir, exist_ok=True)
    output_path = os.path.join(figures_dir, 'correlation_heatmap.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Correlation heatmap saved to {output_path}")

def run_stress_driver_analysis(df, output_dir):
    """
    Main function to run complete stress driver analysis.
    
    This analysis answers: "WHY is stress happening?"
    
    Outputs:
    --------
    - Correlation matrix CSV
    - Correlation heatmap PNG
    - Interpretation text (printed to console)
    """
    print("\n" + "="*60)
    print("STRESS DRIVER ANALYSIS")
    print("="*60)
    print("Analyzing which components drive service stress...")
    
    # Compute correlations
    corr_matrix = compute_stress_correlations(df)
    
    if corr_matrix.empty:
        print("Error: Could not compute correlations. Check data columns.")
        return
    
    # Save correlation matrix
    tables_dir = os.path.join(output_dir, 'outputs', 'tables')
    os.makedirs(tables_dir, exist_ok=True)
    corr_csv = os.path.join(tables_dir, 'stress_driver_correlations.csv')
    corr_matrix.to_csv(corr_csv)
    print(f"\nCorrelation matrix saved to {corr_csv}")
    
    # Print correlation matrix
    print("\nCorrelation Matrix:")
    print(corr_matrix.round(3))
    
    # Generate and print interpretations
    interpretations = interpret_correlations(corr_matrix)
    print("\n" + "="*60)
    print("INTERPRETATION FOR POLICY REVIEWERS:")
    print("="*60)
    print(interpretations)
    
    # Generate visualization
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    os.makedirs(figures_dir, exist_ok=True)
    plot_correlation_heatmap(corr_matrix, output_dir)
    
    print("\n" + "="*60)
    print("Stress Driver Analysis Complete")
    print("="*60)


