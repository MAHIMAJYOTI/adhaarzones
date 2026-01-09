"""
Stress Stability & Persistence Analysis Module

Purpose: Differentiate temporary stress spikes from persistent stress zones.
This helps UIDAI identify districts that need sustained intervention vs those
experiencing temporary issues.

Policy Relevance: Persistent stress zones require long-term infrastructure investment
and policy changes, while temporary spikes may only need short-term resource deployment.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def compute_stress_persistence(df):
    """
    Calculate stress persistence score for each district.
    
    Persistence = (Number of days classified as High Stress) / (Total days observed)
    
    This metric answers: "Is stress temporary or systemic?"
    
    UIDAI Value:
    - High persistence (>0.5) → Systemic issue requiring infrastructure/policy change
    - Low persistence (<0.2) → Temporary spike, may resolve with short-term intervention
    - Medium persistence (0.2-0.5) → Intermittent issues, monitor closely
    
    Parameters:
    -----------
    df : pd.DataFrame
        Analytical dataset with date, state, district, and stress_category columns
    
    Returns:
    --------
    pd.DataFrame : District-level persistence statistics
    """
    # Ensure required columns exist
    required_cols = ['date', 'state', 'district', 'stress_category']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"Warning: Missing columns for persistence analysis: {missing_cols}")
        return pd.DataFrame()
    
    # Convert date to datetime if not already
    if not pd.api.types.is_datetime64_any_dtype(df['date']):
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # Group by district and compute persistence metrics
    district_stats = []
    
    for (state, district), group in df.groupby(['state', 'district']):
        total_days = len(group)
        
        if total_days == 0:
            continue
        
        # Count high stress days
        high_stress_days = len(group[group['stress_category'] == 'High Stress'])
        
        # Calculate persistence score
        persistence_score = high_stress_days / total_days if total_days > 0 else 0
        
        # Count days in each category
        category_counts = group['stress_category'].value_counts().to_dict()
        
        # Get average stress ratio for context
        avg_stress_ratio = group['service_stress_ratio'].mean() if 'service_stress_ratio' in group.columns else 0
        
        district_stats.append({
            'state': state,
            'district': district,
            'total_days_observed': total_days,
            'high_stress_days': high_stress_days,
            'moderate_stress_days': category_counts.get('Moderate Stress', 0),
            'low_stress_days': category_counts.get('Low Stress', 0),
            'stress_persistence': persistence_score,
            'avg_stress_ratio': avg_stress_ratio
        })
    
    persistence_df = pd.DataFrame(district_stats)
    
    # Classify persistence level for easy interpretation
    def classify_persistence(score):
        """Classify persistence into interpretable categories."""
        if score >= 0.5:
            return 'Persistent Stress'
        elif score >= 0.2:
            return 'Intermittent Stress'
        elif score > 0:
            return 'Occasional Stress'
        else:
            return 'No High Stress'
    
    persistence_df['persistence_category'] = persistence_df['stress_persistence'].apply(classify_persistence)
    
    # Sort by persistence (most persistent first)
    persistence_df = persistence_df.sort_values('stress_persistence', ascending=False)
    
    return persistence_df

def plot_persistence_bar_chart(persistence_df, output_dir, top_n=15):
    """
    Generate bar chart of top districts by stress persistence.
    
    This visualization helps UIDAI officials quickly identify districts
    with systemic (persistent) stress issues that require long-term solutions.
    
    Parameters:
    -----------
    persistence_df : pd.DataFrame
        Output from compute_stress_persistence
    output_dir : str
        Directory to save the figure
    top_n : int
        Number of top districts to display
    """
    if persistence_df.empty:
        print("Warning: Empty persistence data, skipping visualization")
        return
    
    # Get top N districts
    top_districts = persistence_df.head(top_n).copy()
    
    # Create district label with state for clarity
    top_districts['district_label'] = (
        top_districts['district'] + ', ' + top_districts['state']
    )
    
    # Create figure
    plt.figure(figsize=(12, 8))
    
    # Create color map based on persistence category
    color_map = {
        'Persistent Stress': '#d62728',      # Red - urgent attention
        'Intermittent Stress': '#ff7f0e',    # Orange - monitor closely
        'Occasional Stress': '#2ca02c',      # Green - occasional issues
        'No High Stress': '#1f77b4'          # Blue - no high stress
    }
    
    colors = [color_map.get(cat, '#808080') for cat in top_districts['persistence_category']]
    
    # Create horizontal bar chart
    bars = plt.barh(
        range(len(top_districts)),
        top_districts['stress_persistence'],
        color=colors,
        alpha=0.8
    )
    
    # Customize chart
    plt.yticks(range(len(top_districts)), top_districts['district_label'])
    plt.xlabel(
        'Stress Persistence Score\n'
        '(Proportion of days classified as High Stress)',
        fontsize=12
    )
    plt.ylabel('District', fontsize=12)
    plt.title(
        f'Top {top_n} Districts by Stress Persistence\n'
        '(Higher scores indicate systemic, persistent stress requiring long-term intervention)',
        fontsize=14,
        fontweight='bold',
        pad=20
    )
    
    # Add value labels on bars
    for i, (idx, row) in enumerate(top_districts.iterrows()):
        plt.text(
            row['stress_persistence'] + 0.01,
            i,
            f"{row['stress_persistence']:.2f}",
            va='center',
            fontsize=9
        )
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=color, label=label)
        for label, color in color_map.items()
    ]
    plt.legend(handles=legend_elements, loc='lower right', fontsize=9)
    
    plt.gca().invert_yaxis()
    plt.tight_layout()
    
    # Save figure
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    os.makedirs(figures_dir, exist_ok=True)
    output_path = os.path.join(figures_dir, 'stress_persistence_bar.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Persistence bar chart saved to {output_path}")

def run_stress_stability_analysis(df, output_dir):
    """
    Main function to run complete stress stability analysis.
    
    This analysis answers: "Is stress temporary or systemic?"
    
    Outputs:
    --------
    - Persistence statistics CSV
    - Persistence bar chart PNG
    - Summary statistics (printed to console)
    """
    print("\n" + "="*60)
    print("STRESS STABILITY & PERSISTENCE ANALYSIS")
    print("="*60)
    print("Identifying persistent vs temporary stress zones...")
    
    # Compute persistence
    persistence_df = compute_stress_persistence(df)
    
    if persistence_df.empty:
        print("Error: Could not compute persistence. Check data columns.")
        return
    
    # Save persistence statistics
    tables_dir = os.path.join(output_dir, 'outputs', 'tables')
    os.makedirs(tables_dir, exist_ok=True)
    persistence_csv = os.path.join(tables_dir, 'stress_persistence.csv')
    persistence_df.to_csv(persistence_csv, index=False)
    print(f"\nPersistence statistics saved to {persistence_csv}")
    
    # Print summary statistics
    print("\n" + "="*60)
    print("PERSISTENCE SUMMARY:")
    print("="*60)
    print(f"Total districts analyzed: {len(persistence_df)}")
    print(f"\nPersistence Category Distribution:")
    print(persistence_df['persistence_category'].value_counts())
    
    # Top persistent districts
    print(f"\nTop 10 Most Persistent Stress Zones:")
    top_persistent = persistence_df.head(10)[
        ['state', 'district', 'stress_persistence', 'high_stress_days', 
         'total_days_observed', 'persistence_category']
    ]
    print(top_persistent.to_string(index=False))
    
    # Policy interpretation
    persistent_count = len(persistence_df[persistence_df['persistence_category'] == 'Persistent Stress'])
    print(f"\n" + "="*60)
    print("POLICY INTERPRETATION:")
    print("="*60)
    print(f"{persistent_count} districts show Persistent Stress (≥50% days in High Stress).")
    print("These districts require:")
    print("  - Long-term infrastructure investment")
    print("  - Policy intervention")
    print("  - Sustained resource allocation")
    print("\nDistricts with Intermittent Stress (20-50%) need:")
    print("  - Close monitoring")
    print("  - Targeted intervention during stress periods")
    
    # Generate visualization
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    os.makedirs(figures_dir, exist_ok=True)
    plot_persistence_bar_chart(persistence_df, output_dir)
    
    print("\n" + "="*60)
    print("Stress Stability Analysis Complete")
    print("="*60)


