"""
Advanced Visualization Module

Purpose: Generate additional visualizations that provide deeper insights
and demonstrate analytical sophistication.

Policy Relevance: These visualizations help UIDAI officials quickly
understand complex patterns and make informed decisions.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def plot_state_comparison(state_df, output_dir):
    """
    Generate state-level comparison visualization.
    
    Shows which states have highest stress and enables state-level
    policy coordination.
    """
    top_states = state_df.head(15).copy()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # State stress ratio
    ax1.barh(range(len(top_states)), top_states['state_stress_ratio'], color='coral')
    ax1.set_yticks(range(len(top_states)))
    ax1.set_yticklabels(top_states['state'], fontsize=9)
    ax1.set_xlabel('Average State Stress Ratio', fontsize=11)
    ax1.set_title('Top 15 States by Average Stress Ratio', fontsize=12, fontweight='bold')
    ax1.invert_yaxis()
    ax1.grid(axis='x', alpha=0.3)
    
    # High stress districts percentage
    ax2.barh(range(len(top_states)), top_states['high_stress_pct'], color='darkred')
    ax2.set_yticks(range(len(top_states)))
    ax2.set_yticklabels(top_states['state'], fontsize=9)
    ax2.set_xlabel('Percentage of Districts with High Stress', fontsize=11)
    ax2.set_title('High Stress District Percentage by State', fontsize=12, fontweight='bold')
    ax2.invert_yaxis()
    ax2.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'state_comparison.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"State comparison chart saved to {output_path}")

def plot_stress_vs_volume_scatter(df, output_dir):
    """
    Scatter plot showing relationship between enrolment volume and stress.
    
    Identifies districts with high volume and high stress (capacity issues)
    vs low volume and high stress (quality issues).
    """
    district_agg = df.groupby(['state', 'district']).agg({
        'total_enrolments': 'sum',
        'service_stress_ratio': 'mean',
        'stress_category': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown'
    }).reset_index()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Color by stress category
    colors = {'Low Stress': 'green', 'Moderate Stress': 'orange', 'High Stress': 'red'}
    for category in district_agg['stress_category'].unique():
        subset = district_agg[district_agg['stress_category'] == category]
        ax.scatter(
            subset['total_enrolments'],
            subset['service_stress_ratio'],
            label=category,
            alpha=0.6,
            s=50,
            c=colors.get(category, 'gray')
        )
    
    ax.set_xlabel('Total Enrolments (Log Scale)', fontsize=11)
    ax.set_ylabel('Service Stress Ratio', fontsize=11)
    ax.set_title('Enrolment Volume vs Service Stress Ratio\n(Identifies capacity vs quality issues)', fontsize=12, fontweight='bold')
    ax.set_xscale('log')
    ax.legend()
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'stress_vs_volume.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Stress vs volume scatter plot saved to {output_path}")

def plot_risk_heatmap(risk_df, output_dir):
    """
    Generate risk heatmap showing district risk levels.
    
    Visual representation of risk assessment for quick identification
    of high-risk districts.
    """
    # Sample top 20 high-risk districts for visualization
    top_risk = risk_df.head(20).copy()
    top_risk['district_label'] = top_risk['district'] + ', ' + top_risk['state']
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Create risk level color mapping
    risk_colors = {'Low Risk': 'green', 'Medium Risk': 'orange', 'High Risk': 'red'}
    colors = [risk_colors.get(level, 'gray') for level in top_risk['risk_level']]
    
    bars = ax.barh(range(len(top_risk)), top_risk['risk_score'], color=colors, alpha=0.7)
    ax.set_yticks(range(len(top_risk)))
    ax.set_yticklabels(top_risk['district_label'], fontsize=8)
    ax.set_xlabel('Risk Score', fontsize=11)
    ax.set_title('Top 20 Districts by Risk Score\n(Combined stress, persistence, and trend factors)', fontsize=12, fontweight='bold')
    ax.invert_yaxis()
    ax.grid(axis='x', alpha=0.3)
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=color, label=level) for level, color in risk_colors.items()]
    ax.legend(handles=legend_elements, loc='lower right')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'risk_heatmap.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Risk heatmap saved to {output_path}")

def plot_best_vs_worst(best_df, worst_df, output_dir):
    """
    Compare best and worst performing districts.
    
    Enables identification of best practices and problem patterns.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Best performers
    best_df['label'] = best_df['district'] + ', ' + best_df['state']
    ax1.barh(range(len(best_df)), best_df['total_enrolments'], color='green', alpha=0.7)
    ax1.set_yticks(range(len(best_df)))
    ax1.set_yticklabels(best_df['label'], fontsize=8)
    ax1.set_xlabel('Total Enrolments', fontsize=11)
    ax1.set_title('Top 10 Best Performing Districts\n(Low Stress, High Enrolment)', fontsize=12, fontweight='bold')
    ax1.invert_yaxis()
    ax1.grid(axis='x', alpha=0.3)
    
    # Worst performers
    worst_df['label'] = worst_df['district'] + ', ' + worst_df['state']
    ax2.barh(range(len(worst_df)), worst_df['service_stress_ratio'], color='red', alpha=0.7)
    ax2.set_yticks(range(len(worst_df)))
    ax2.set_yticklabels(worst_df['label'], fontsize=8)
    ax2.set_xlabel('Service Stress Ratio', fontsize=11)
    ax2.set_title('Top 10 Worst Performing Districts\n(Highest Stress Ratios)', fontsize=12, fontweight='bold')
    ax2.invert_yaxis()
    ax2.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'best_vs_worst_districts.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Best vs worst comparison saved to {output_path}")

def generate_all_advanced_visualizations(insights_dict, output_dir, merged_df=None):
    """
    Generate all advanced visualizations.
    
    Parameters:
    -----------
    insights_dict : dict
        Dictionary containing insights from run_advanced_insights
    output_dir : str
        Base output directory
    merged_df : pd.DataFrame, optional
        Merged dataset for stress vs volume scatter plot
    """
    os.makedirs(os.path.join(output_dir, 'outputs', 'figures'), exist_ok=True)
    
    print("\n" + "="*60)
    print("GENERATING ADVANCED VISUALIZATIONS")
    print("="*60)
    
    if 'state_insights' in insights_dict:
        plot_state_comparison(insights_dict['state_insights'], output_dir)
    
    if 'comparison' in insights_dict:
        plot_best_vs_worst(
            insights_dict['comparison']['best_performers'],
            insights_dict['comparison']['worst_performers'],
            output_dir
        )
    
    if 'risk_assessment' in insights_dict:
        plot_risk_heatmap(insights_dict['risk_assessment'], output_dir)
    
    # Generate stress vs volume scatter if merged_df is provided
    if merged_df is not None:
        plot_stress_vs_volume_scatter(merged_df, output_dir)
    
    print("\n" + "="*60)
    print("Advanced Visualizations Complete")
    print("="*60)

