"""
Temporal Stress Trend Analysis Module

Purpose: Capture directional change in service stress over time.
This helps UIDAI understand if stress is improving or worsening in each district.

Policy Relevance: Districts with worsening trends need immediate attention,
while improving trends indicate successful interventions or natural resolution.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def compute_stress_trend_change(df):
    """
    Calculate stress trend change for each district.
    
    Compares mean stress ratio in early period (first 50% of dates) vs
    late period (last 50% of dates).
    
    stress_delta = late_period_mean - early_period_mean
    
    UIDAI Value:
    - Positive delta → Worsening stress (needs intervention)
    - Negative delta → Improving conditions (monitor for sustainability)
    - Near zero → Stable conditions
    
    Parameters:
    -----------
    df : pd.DataFrame
        Analytical dataset with date, state, district, and service_stress_ratio columns
    
    Returns:
    --------
    pd.DataFrame : District-level trend change statistics
    """
    # Ensure required columns exist
    required_cols = ['date', 'state', 'district', 'service_stress_ratio']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"Warning: Missing columns for trend analysis: {missing_cols}")
        return pd.DataFrame()
    
    # Convert date to datetime if not already
    if not pd.api.types.is_datetime64_any_dtype(df['date']):
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # Remove invalid dates
    df = df.dropna(subset=['date'])
    
    if len(df) == 0:
        print("Warning: No valid dates found for trend analysis")
        return pd.DataFrame()
    
    # Get date range
    min_date = df['date'].min()
    max_date = df['date'].max()
    date_range = max_date - min_date
    
    if pd.isna(date_range) or date_range.total_seconds() == 0:
        print("Warning: Insufficient date range for trend analysis")
        return pd.DataFrame()
    
    # Define split point (50% of timeline)
    split_date = min_date + date_range / 2
    
    district_trends = []
    
    for (state, district), group in df.groupby(['state', 'district']):
        # Ensure we have enough data points
        if len(group) < 2:
            continue
        
        # Split into early and late periods
        early_period = group[group['date'] <= split_date]
        late_period = group[group['date'] > split_date]
        
        # Need at least one observation in each period
        if len(early_period) == 0 or len(late_period) == 0:
            continue
        
        # Compute mean stress ratio in each period
        early_mean = early_period['service_stress_ratio'].mean()
        late_mean = late_period['service_stress_ratio'].mean()
        
        # Calculate delta (change)
        stress_delta = late_mean - early_mean
        
        # Calculate percentage change for interpretation
        if early_mean > 0:
            pct_change = (stress_delta / early_mean) * 100
        else:
            pct_change = 0 if stress_delta == 0 else np.inf
        
        # Get overall statistics for context
        total_obs = len(group)
        early_obs = len(early_period)
        late_obs = len(late_period)
        overall_mean = group['service_stress_ratio'].mean()
        
        district_trends.append({
            'state': state,
            'district': district,
            'early_period_mean_stress': early_mean,
            'late_period_mean_stress': late_mean,
            'stress_delta': stress_delta,
            'pct_change': pct_change,
            'early_period_observations': early_obs,
            'late_period_observations': late_obs,
            'total_observations': total_obs,
            'overall_mean_stress': overall_mean
        })
    
    trend_df = pd.DataFrame(district_trends)
    
    if trend_df.empty:
        return trend_df
    
    # Classify trend direction for easy interpretation
    def classify_trend(delta, pct_change):
        """Classify trend into interpretable categories."""
        if pd.isna(delta) or pd.isna(pct_change):
            return 'Insufficient Data'
        
        # Use both absolute and percentage change
        if abs(pct_change) > 20:  # Significant change (>20%)
            if delta > 0:
                return 'Significantly Worsening'
            else:
                return 'Significantly Improving'
        elif abs(pct_change) > 10:  # Moderate change (10-20%)
            if delta > 0:
                return 'Moderately Worsening'
            else:
                return 'Moderately Improving'
        elif abs(delta) > 0.1:  # Small but meaningful change
            if delta > 0:
                return 'Slightly Worsening'
            else:
                return 'Slightly Improving'
        else:
            return 'Stable'
    
    trend_df['trend_category'] = trend_df.apply(
        lambda row: classify_trend(row['stress_delta'], row['pct_change']),
        axis=1
    )
    
    # Sort by absolute delta (most significant changes first)
    trend_df['abs_delta'] = trend_df['stress_delta'].abs()
    trend_df = trend_df.sort_values('abs_delta', ascending=False)
    trend_df = trend_df.drop('abs_delta', axis=1)
    
    return trend_df

def plot_trend_delta_chart(trend_df, output_dir, top_n=20):
    """
    Generate visualization of stress trend changes.
    
    This chart shows which districts are improving vs worsening,
    helping UIDAI prioritize intervention efforts.
    
    Parameters:
    -----------
    trend_df : pd.DataFrame
        Output from compute_stress_trend_change
    output_dir : str
        Directory to save the figure
    top_n : int
        Number of districts to display (by absolute change)
    """
    if trend_df.empty:
        print("Warning: Empty trend data, skipping visualization")
        return
    
    # Get top N districts by absolute change
    top_trends = trend_df.head(top_n).copy()
    
    # Create district label
    top_trends['district_label'] = (
        top_trends['district'] + ', ' + top_trends['state']
    )
    
    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # Color map for trend categories
    color_map = {
        'Significantly Worsening': '#d62728',    # Red - urgent
        'Moderately Worsening': '#ff7f0e',       # Orange - attention needed
        'Slightly Worsening': '#ffbb78',          # Light orange
        'Stable': '#7f7f7f',                      # Gray
        'Slightly Improving': '#98df8a',         # Light green
        'Moderately Improving': '#2ca02c',       # Green - positive
        'Significantly Improving': '#1f77b4',     # Blue - very positive
        'Insufficient Data': '#d3d3d3'            # Light gray
    }
    
    # Plot 1: Bar chart of stress delta
    colors = [color_map.get(cat, '#808080') for cat in top_trends['trend_category']]
    
    bars = ax1.barh(
        range(len(top_trends)),
        top_trends['stress_delta'],
        color=colors,
        alpha=0.8
    )
    
    ax1.axvline(x=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
    ax1.set_yticks(range(len(top_trends)))
    ax1.set_yticklabels(top_trends['district_label'], fontsize=9)
    ax1.set_xlabel(
        'Stress Trend Change (Late Period - Early Period)\n'
        '(Positive = Worsening, Negative = Improving)',
        fontsize=11
    )
    ax1.set_title(
        f'Top {top_n} Districts by Stress Trend Change',
        fontsize=12,
        fontweight='bold'
    )
    ax1.invert_yaxis()
    ax1.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (idx, row) in enumerate(top_trends.iterrows()):
        label = f"{row['stress_delta']:.2f}"
        ax1.text(
            row['stress_delta'] + (0.01 if row['stress_delta'] >= 0 else -0.01),
            i,
            label,
            va='center',
            ha='left' if row['stress_delta'] >= 0 else 'right',
            fontsize=8
        )
    
    # Plot 2: Scatter plot of early vs late period
    scatter_colors = [color_map.get(cat, '#808080') for cat in trend_df['trend_category']]
    
    scatter = ax2.scatter(
        trend_df['early_period_mean_stress'],
        trend_df['late_period_mean_stress'],
        c=scatter_colors,
        alpha=0.6,
        s=50
    )
    
    # Add diagonal line (no change)
    max_val = max(
        trend_df['early_period_mean_stress'].max(),
        trend_df['late_period_mean_stress'].max()
    )
    ax2.plot([0, max_val], [0, max_val], 'k--', alpha=0.3, label='No Change')
    
    ax2.set_xlabel('Early Period Mean Stress Ratio', fontsize=11)
    ax2.set_ylabel('Late Period Mean Stress Ratio', fontsize=11)
    ax2.set_title(
        'Stress Trend: Early vs Late Period Comparison',
        fontsize=12,
        fontweight='bold'
    )
    ax2.legend()
    ax2.grid(alpha=0.3)
    
    # Overall title
    fig.suptitle(
        'Temporal Stress Trend Analysis\n'
        '(Districts above diagonal line are worsening, below are improving)',
        fontsize=14,
        fontweight='bold',
        y=1.02
    )
    
    plt.tight_layout()
    
    # Save figure
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    os.makedirs(figures_dir, exist_ok=True)
    output_path = os.path.join(figures_dir, 'stress_trend_delta.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Trend delta chart saved to {output_path}")

def run_temporal_trend_analysis(df, output_dir):
    """
    Main function to run complete temporal trend analysis.
    
    This analysis answers: "Is stress improving or worsening?"
    
    Outputs:
    --------
    - Trend change statistics CSV
    - Trend delta visualization PNG
    - Summary statistics (printed to console)
    """
    print("\n" + "="*60)
    print("TEMPORAL STRESS TREND ANALYSIS")
    print("="*60)
    print("Analyzing stress trends over time...")
    
    # Compute trend changes
    trend_df = compute_stress_trend_change(df)
    
    if trend_df.empty:
        print("Error: Could not compute trends. Check data columns and date range.")
        return
    
    # Save trend statistics
    tables_dir = os.path.join(output_dir, 'outputs', 'tables')
    os.makedirs(tables_dir, exist_ok=True)
    trend_csv = os.path.join(tables_dir, 'stress_trend_change.csv')
    trend_df.to_csv(trend_csv, index=False)
    print(f"\nTrend change statistics saved to {trend_csv}")
    
    # Print summary statistics
    print("\n" + "="*60)
    print("TREND SUMMARY:")
    print("="*60)
    print(f"Total districts analyzed: {len(trend_df)}")
    print(f"\nTrend Category Distribution:")
    print(trend_df['trend_category'].value_counts())
    
    # Districts with significant changes
    worsening = trend_df[trend_df['trend_category'].str.contains('Worsening', na=False)]
    improving = trend_df[trend_df['trend_category'].str.contains('Improving', na=False)]
    
    print(f"\nDistricts with Worsening Trends: {len(worsening)}")
    if len(worsening) > 0:
        print("Top 5 Worsening Districts:")
        print(worsening.head(5)[['state', 'district', 'stress_delta', 'pct_change', 'trend_category']].to_string(index=False))
    
    print(f"\nDistricts with Improving Trends: {len(improving)}")
    if len(improving) > 0:
        print("Top 5 Improving Districts:")
        print(improving.head(5)[['state', 'district', 'stress_delta', 'pct_change', 'trend_category']].to_string(index=False))
    
    # Policy interpretation
    print(f"\n" + "="*60)
    print("POLICY INTERPRETATION:")
    print("="*60)
    print(f"{len(worsening)} districts show worsening stress trends.")
    print("These districts require:")
    print("  - Immediate investigation of root causes")
    print("  - Resource deployment")
    print("  - Policy intervention")
    print(f"\n{len(improving)} districts show improving trends.")
    print("These districts should:")
    print("  - Continue current interventions")
    print("  - Monitor for sustainability")
    print("  - Share best practices with other districts")
    
    # Generate visualization
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    os.makedirs(figures_dir, exist_ok=True)
    plot_trend_delta_chart(trend_df, output_dir)
    
    print("\n" + "="*60)
    print("Temporal Trend Analysis Complete")
    print("="*60)


