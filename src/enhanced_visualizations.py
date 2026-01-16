"""
Enhanced Visualizations Module

Generates comprehensive visualizations for all enhanced insights including:
- Age group analysis charts
- Temporal pattern visualizations
- Efficiency metrics charts
- Update type breakdowns
- Geographic clustering visualizations
- Service quality indicators
- Predictive trend charts
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def plot_age_group_analysis(age_insights, output_dir):
    """Visualize age group patterns for enrolments and updates."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Enrolment by Age Group
    if 'enrolment_by_age' in age_insights and age_insights['enrolment_by_age']:
        enrol_data = age_insights['enrolment_by_age']
        ax1 = axes[0, 0]
        age_groups = list(enrol_data.keys())
        values = list(enrol_data.values())
        bars = ax1.bar(range(len(age_groups)), values, color='steelblue', alpha=0.7)
        ax1.set_xticks(range(len(age_groups)))
        ax1.set_xticklabels([ag.replace('age_', '').replace('_', '-') for ag in age_groups], rotation=45, ha='right')
        ax1.set_ylabel('Total Enrolments', fontsize=11)
        ax1.set_title('Enrolments by Age Group', fontsize=12, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}', ha='center', va='bottom', fontsize=9)
    
    # 2. Demographic Updates by Age Group
    if 'demographic_updates_by_age' in age_insights and age_insights['demographic_updates_by_age']:
        demo_data = age_insights['demographic_updates_by_age']
        ax2 = axes[0, 1]
        age_groups = list(demo_data.keys())
        values = list(demo_data.values())
        bars = ax2.bar(range(len(age_groups)), values, color='coral', alpha=0.7)
        ax2.set_xticks(range(len(age_groups)))
        ax2.set_xticklabels([ag.replace('demo_age_', '').replace('_', '-') for ag in age_groups], rotation=45, ha='right')
        ax2.set_ylabel('Total Demographic Updates', fontsize=11)
        ax2.set_title('Demographic Updates by Age Group', fontsize=12, fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}', ha='center', va='bottom', fontsize=9)
    
    # 3. Biometric Updates by Age Group
    if 'biometric_updates_by_age' in age_insights and age_insights['biometric_updates_by_age']:
        bio_data = age_insights['biometric_updates_by_age']
        ax3 = axes[1, 0]
        age_groups = list(bio_data.keys())
        values = list(bio_data.values())
        bars = ax3.bar(range(len(age_groups)), values, color='darkred', alpha=0.7)
        ax3.set_xticks(range(len(age_groups)))
        ax3.set_xticklabels([ag.replace('bio_age_', '').replace('_', '-') for ag in age_groups], rotation=45, ha='right')
        ax3.set_ylabel('Total Biometric Updates', fontsize=11)
        ax3.set_title('Biometric Updates by Age Group', fontsize=12, fontweight='bold')
        ax3.grid(axis='y', alpha=0.3)
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}', ha='center', va='bottom', fontsize=9)
    
    # 4. Age-Specific Stress Ratios
    if 'age_specific_stress_ratios' in age_insights and age_insights['age_specific_stress_ratios']:
        stress_data = age_insights['age_specific_stress_ratios']
        ax4 = axes[1, 1]
        age_groups = list(stress_data.keys())
        values = list(stress_data.values())
        bars = ax4.bar(range(len(age_groups)), values, color='purple', alpha=0.7)
        ax4.set_xticks(range(len(age_groups)))
        ax4.set_xticklabels(age_groups, rotation=45, ha='right')
        ax4.set_ylabel('Stress Ratio', fontsize=11)
        ax4.set_title('Age-Specific Service Stress Ratios', fontsize=12, fontweight='bold')
        ax4.grid(axis='y', alpha=0.3)
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.2f}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'age_group_analysis.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Age group analysis chart saved to {output_path}")

def plot_temporal_patterns(temporal_insights, output_dir):
    """Visualize day-of-week and monthly patterns."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Day of Week - Enrolments
    if 'day_of_week_patterns' in temporal_insights:
        dow_df = temporal_insights['day_of_week_patterns'].copy()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_df['day_of_week'] = pd.Categorical(dow_df['day_of_week'], categories=day_order, ordered=True)
        dow_df = dow_df.sort_values('day_of_week')
        
        ax1 = axes[0, 0]
        ax1.plot(range(len(dow_df)), dow_df['total_enrolments'], marker='o', linewidth=2, markersize=8, color='steelblue')
        ax1.set_xticks(range(len(dow_df)))
        ax1.set_xticklabels(dow_df['day_of_week'], rotation=45, ha='right')
        ax1.set_ylabel('Total Enrolments', fontsize=11)
        ax1.set_title('Enrolments by Day of Week', fontsize=12, fontweight='bold')
        ax1.grid(alpha=0.3)
    
    # 2. Day of Week - Stress Ratio
    if 'day_of_week_patterns' in temporal_insights:
        ax2 = axes[0, 1]
        ax2.bar(range(len(dow_df)), dow_df['dow_stress_ratio'], color='coral', alpha=0.7)
        ax2.set_xticks(range(len(dow_df)))
        ax2.set_xticklabels(dow_df['day_of_week'], rotation=45, ha='right')
        ax2.set_ylabel('Stress Ratio', fontsize=11)
        ax2.set_title('Service Stress Ratio by Day of Week', fontsize=12, fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)
    
    # 3. Monthly Enrolments
    if 'monthly_patterns' in temporal_insights:
        monthly_df = temporal_insights['monthly_patterns'].copy()
        month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        monthly_df['month_name'] = pd.Categorical(monthly_df['month_name'], categories=month_order, ordered=True)
        monthly_df = monthly_df.sort_values('month_name')
        
        ax3 = axes[1, 0]
        ax3.plot(range(len(monthly_df)), monthly_df['total_enrolments'], marker='o', linewidth=2, markersize=8, color='steelblue')
        ax3.set_xticks(range(len(monthly_df)))
        ax3.set_xticklabels(monthly_df['month_name'], rotation=45, ha='right')
        ax3.set_ylabel('Total Enrolments', fontsize=11)
        ax3.set_title('Enrolments by Month', fontsize=12, fontweight='bold')
        ax3.grid(alpha=0.3)
    
    # 4. Monthly Stress Ratio
    if 'monthly_patterns' in temporal_insights:
        ax4 = axes[1, 1]
        ax4.bar(range(len(monthly_df)), monthly_df['monthly_stress_ratio'], color='darkred', alpha=0.7)
        ax4.set_xticks(range(len(monthly_df)))
        ax4.set_xticklabels(monthly_df['month_name'], rotation=45, ha='right')
        ax4.set_ylabel('Stress Ratio', fontsize=11)
        ax4.set_title('Service Stress Ratio by Month', fontsize=12, fontweight='bold')
        ax4.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'temporal_patterns.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Temporal patterns chart saved to {output_path}")

def plot_efficiency_metrics(efficiency_df, output_dir):
    """Visualize district efficiency metrics."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Enrolments per Day Distribution
    ax1 = axes[0, 0]
    ax1.hist(efficiency_df['enrolments_per_day'], bins=50, color='steelblue', alpha=0.7, edgecolor='black')
    ax1.set_xlabel('Enrolments per Day', fontsize=11)
    ax1.set_ylabel('Number of Districts', fontsize=11)
    ax1.set_title('Distribution of Enrolments per Day', fontsize=12, fontweight='bold')
    ax1.grid(axis='y', alpha=0.3)
    ax1.set_xscale('log')
    
    # 2. Efficiency Score vs Service Throughput
    ax2 = axes[0, 1]
    scatter = ax2.scatter(efficiency_df['service_throughput'], efficiency_df['efficiency_score'],
                         c=efficiency_df['service_stress_ratio'] if 'service_stress_ratio' in efficiency_df.columns else 'blue',
                         cmap='RdYlGn_r', alpha=0.6, s=50)
    ax2.set_xlabel('Service Throughput (Operations per Day)', fontsize=11)
    ax2.set_ylabel('Efficiency Score', fontsize=11)
    ax2.set_title('Efficiency vs Throughput', fontsize=12, fontweight='bold')
    ax2.set_xscale('log')
    ax2.grid(alpha=0.3)
    if 'service_stress_ratio' in efficiency_df.columns:
        plt.colorbar(scatter, ax=ax2, label='Stress Ratio')
    
    # 3. Capacity Categories
    ax3 = axes[1, 0]
    capacity_counts = efficiency_df['capacity_category'].value_counts()
    ax3.bar(range(len(capacity_counts)), capacity_counts.values, color=['green', 'yellow', 'orange', 'red'], alpha=0.7)
    ax3.set_xticks(range(len(capacity_counts)))
    ax3.set_xticklabels(capacity_counts.index, rotation=45, ha='right')
    ax3.set_ylabel('Number of Districts', fontsize=11)
    ax3.set_title('District Capacity Distribution', fontsize=12, fontweight='bold')
    ax3.grid(axis='y', alpha=0.3)
    
    # 4. Top 15 Most Efficient Districts
    ax4 = axes[1, 1]
    top_efficient = efficiency_df.nlargest(15, 'efficiency_score')
    top_efficient['label'] = top_efficient['district'] + ', ' + top_efficient['state']
    ax4.barh(range(len(top_efficient)), top_efficient['efficiency_score'], color='green', alpha=0.7)
    ax4.set_yticks(range(len(top_efficient)))
    ax4.set_yticklabels(top_efficient['label'], fontsize=8)
    ax4.set_xlabel('Efficiency Score', fontsize=11)
    ax4.set_title('Top 15 Most Efficient Districts', fontsize=12, fontweight='bold')
    ax4.invert_yaxis()
    ax4.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'efficiency_metrics.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Efficiency metrics chart saved to {output_path}")

def plot_update_type_breakdown(update_breakdown, output_dir):
    """Visualize demographic vs biometric update breakdown."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    district_df = update_breakdown['district_breakdown']
    
    # 1. Overall Update Type Pie Chart
    ax1 = axes[0, 0]
    demo_pct = update_breakdown.get('overall_demo_pct', 0)
    bio_pct = update_breakdown.get('overall_bio_pct', 0)
    ax1.pie([demo_pct, bio_pct], labels=['Demographic Updates', 'Biometric Updates'],
           autopct='%1.1f%%', startangle=90, colors=['coral', 'darkred'])
    ax1.set_title('Overall Update Type Distribution', fontsize=12, fontweight='bold')
    
    # 2. Update Type Dominance by District
    ax2 = axes[0, 1]
    type_counts = district_df['update_type_dominance'].value_counts()
    ax2.bar(range(len(type_counts)), type_counts.values, color=['steelblue', 'coral', 'darkred'], alpha=0.7)
    ax2.set_xticks(range(len(type_counts)))
    ax2.set_xticklabels(type_counts.index)
    ax2.set_ylabel('Number of Districts', fontsize=11)
    ax2.set_title('Update Type Dominance by District', fontsize=12, fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)
    
    # 3. Demographic vs Biometric Scatter
    ax3 = axes[1, 0]
    ax3.scatter(district_df['total_demographic_updates'], district_df['total_biometric_updates'],
               alpha=0.5, s=30, c='purple')
    ax3.set_xlabel('Total Demographic Updates', fontsize=11)
    ax3.set_ylabel('Total Biometric Updates', fontsize=11)
    ax3.set_title('Demographic vs Biometric Updates', fontsize=12, fontweight='bold')
    ax3.set_xscale('log')
    ax3.set_yscale('log')
    ax3.grid(alpha=0.3)
    
    # 4. Top Districts by Update Type
    ax4 = axes[1, 1]
    top_demo = district_df.nlargest(10, 'total_demographic_updates')
    top_demo['label'] = top_demo['district'] + ', ' + top_demo['state']
    x = np.arange(len(top_demo))
    width = 0.35
    ax4.barh(x - width/2, top_demo['total_demographic_updates'], width, label='Demographic', color='coral', alpha=0.7)
    ax4.barh(x + width/2, top_demo['total_biometric_updates'], width, label='Biometric', color='darkred', alpha=0.7)
    ax4.set_yticks(x)
    ax4.set_yticklabels(top_demo['label'], fontsize=7)
    ax4.set_xlabel('Total Updates', fontsize=11)
    ax4.set_title('Top 10 Districts by Update Volume', fontsize=12, fontweight='bold')
    ax4.legend()
    ax4.invert_yaxis()
    ax4.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'update_type_breakdown.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Update type breakdown chart saved to {output_path}")

def plot_geographic_clustering(clustering, output_dir):
    """Visualize geographic clustering of stress zones."""
    if not clustering or 'state_clustering' not in clustering:
        print("Warning: No clustering data available")
        return
    
    state_df = clustering['state_clustering'].copy()
    
    if state_df.empty or len(state_df) == 0:
        print("Warning: State clustering DataFrame is empty")
        return
    
    # Clean and prepare data
    state_df['avg_stress'] = pd.to_numeric(state_df['avg_stress'], errors='coerce').fillna(0)
    state_df['high_stress_count'] = pd.to_numeric(state_df['high_stress_count'], errors='coerce').fillna(0)
    state_df['stress_std'] = pd.to_numeric(state_df['stress_std'], errors='coerce').fillna(0)
    
    # Filter out invalid states and states with very low activity
    state_df = state_df[state_df['state'].notna()]
    state_df = state_df[state_df['state'] != '100000']  # Remove invalid state code
    state_df = state_df[state_df['avg_stress'] > 0]  # Only states with activity
    
    if len(state_df) == 0:
        print("Warning: No valid state data after filtering")
        return
    
    fig, axes = plt.subplots(2, 1, figsize=(14, 12))
    
    # 1. Top States by Average Stress Ratio
    ax1 = axes[0]
    top_states = state_df.nlargest(15, 'avg_stress')
    
    if len(top_states) > 0:
        bars1 = ax1.barh(range(len(top_states)), top_states['avg_stress'], color='darkred', alpha=0.7)
        ax1.set_yticks(range(len(top_states)))
        # Truncate long state names
        state_labels = [s[:30] + '...' if len(s) > 30 else s for s in top_states['state']]
        ax1.set_yticklabels(state_labels, fontsize=9)
        ax1.set_xlabel('Average Stress Ratio', fontsize=11)
        ax1.set_title('Geographic Clustering of Stress Zones by State\n(Top 15 states by average stress ratio)', fontsize=12, fontweight='bold')
        ax1.invert_yaxis()
        ax1.grid(axis='x', alpha=0.3)
        
        # Add value labels on bars
        for i, (idx, row) in enumerate(top_states.iterrows()):
            value = row['avg_stress']
            if value > 0:
                ax1.text(value * 0.02, i, f'{value:.1f}', va='center', ha='left', fontsize=8, fontweight='bold')
    else:
        ax1.text(0.5, 0.5, 'No data available', ha='center', va='center', transform=ax1.transAxes, fontsize=14)
        ax1.set_title('Geographic Clustering of Stress Zones by State', fontsize=12, fontweight='bold')
    
    # 2. States by Stress Variability (Standard Deviation)
    ax2 = axes[1]
    # Use stress_std as a measure of variability/clustering within state
    top_states_std = state_df.nlargest(15, 'stress_std')
    
    if len(top_states_std) > 0 and top_states_std['stress_std'].sum() > 0:
        bars2 = ax2.barh(range(len(top_states_std)), top_states_std['stress_std'], color='coral', alpha=0.7)
        ax2.set_yticks(range(len(top_states_std)))
        state_labels = [s[:30] + '...' if len(s) > 30 else s for s in top_states_std['state']]
        ax2.set_yticklabels(state_labels, fontsize=9)
        ax2.set_xlabel('Stress Ratio Standard Deviation', fontsize=11)
        ax2.set_title('State-Level Stress Variability\n(Higher variability indicates mixed stress levels within state)', fontsize=12, fontweight='bold')
        ax2.invert_yaxis()
        ax2.grid(axis='x', alpha=0.3)
        
        # Add value labels
        for i, (idx, row) in enumerate(top_states_std.iterrows()):
            value = row['stress_std']
            if value > 0:
                ax2.text(value * 0.02, i, f'{value:.1f}', va='center', ha='left', fontsize=8, fontweight='bold')
    else:
        # Fallback to average stress if std is not available
        top_states_alt = state_df.nlargest(15, 'avg_stress')
        if len(top_states_alt) > 0:
            bars2 = ax2.barh(range(len(top_states_alt)), top_states_alt['avg_stress'], color='coral', alpha=0.7)
            ax2.set_yticks(range(len(top_states_alt)))
            state_labels = [s[:30] + '...' if len(s) > 30 else s for s in top_states_alt['state']]
            ax2.set_yticklabels(state_labels, fontsize=9)
            ax2.set_xlabel('Average Stress Ratio', fontsize=11)
            ax2.set_title('State-Level Stress Activity (Alternative View)', fontsize=12, fontweight='bold')
            ax2.invert_yaxis()
            ax2.grid(axis='x', alpha=0.3)
            
            for i, (idx, row) in enumerate(top_states_alt.iterrows()):
                value = row['avg_stress']
                if value > 0:
                    ax2.text(value * 0.02, i, f'{value:.1f}', va='center', ha='left', fontsize=8, fontweight='bold')
        else:
            ax2.text(0.5, 0.5, 'No data available', ha='center', va='center', transform=ax2.transAxes, fontsize=14)
            ax2.set_title('State-Level Stress Variability', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'geographic_clustering.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Geographic clustering chart saved to {output_path}")

def plot_service_quality(quality_indicators, output_dir):
    """Visualize service quality indicators."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    quality_df = quality_indicators['district_quality']
    
    # 1. Quality Category Distribution
    ax1 = axes[0, 0]
    quality_counts = quality_df['quality_category'].value_counts()
    ax1.bar(range(len(quality_counts)), quality_counts.values,
           color=['green', 'yellow', 'orange', 'red'], alpha=0.7)
    ax1.set_xticks(range(len(quality_counts)))
    ax1.set_xticklabels(quality_counts.index, rotation=45, ha='right')
    ax1.set_ylabel('Number of Districts', fontsize=11)
    ax1.set_title('Service Quality Distribution', fontsize=12, fontweight='bold')
    ax1.grid(axis='y', alpha=0.3)
    
    # 2. Update Rate Distribution
    ax2 = axes[0, 1]
    ax2.hist(quality_df['update_rate'], bins=50, color='steelblue', alpha=0.7, edgecolor='black')
    ax2.set_xlabel('Update Rate (Updates / Enrolments)', fontsize=11)
    ax2.set_ylabel('Number of Districts', fontsize=11)
    ax2.set_title('Distribution of Update Rates', fontsize=12, fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)
    
    # 3. Biometric vs Demographic Update Rates
    ax3 = axes[1, 0]
    ax3.scatter(quality_df['demo_update_rate'], quality_df['bio_update_rate'],
               alpha=0.5, s=30, c=quality_df['update_rate'], cmap='RdYlGn_r')
    ax3.set_xlabel('Demographic Update Rate', fontsize=11)
    ax3.set_ylabel('Biometric Update Rate', fontsize=11)
    ax3.set_title('Biometric vs Demographic Update Rates', fontsize=12, fontweight='bold')
    ax3.grid(alpha=0.3)
    plt.colorbar(ax3.collections[0], ax=ax3, label='Overall Update Rate')
    
    # 4. Districts with High Biometric Update Flags
    ax4 = axes[1, 1]
    bio_flag_counts = quality_df['bio_quality_flag'].value_counts()
    ax4.pie(bio_flag_counts.values, labels=['Normal', 'High Bio Updates'],
           autopct='%1.1f%%', startangle=90, colors=['green', 'red'])
    ax4.set_title('Districts with Biometric Quality Flags\n(High bio update rate suggests enrolment quality issues)', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'service_quality.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Service quality chart saved to {output_path}")

def plot_predictive_indicators(predictive, output_dir):
    """Visualize predictive indicators and trends."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    trend_df = predictive['trend_analysis']
    
    # 1. Trend Category Distribution
    ax1 = axes[0, 0]
    trend_counts = trend_df['predictive_category'].value_counts()
    ax1.bar(range(len(trend_counts)), trend_counts.values,
           color=['red', 'orange', 'gray', 'green'], alpha=0.7)
    ax1.set_xticks(range(len(trend_counts)))
    ax1.set_xticklabels(trend_counts.index, rotation=45, ha='right')
    ax1.set_ylabel('Number of Districts', fontsize=11)
    ax1.set_title('Predictive Trend Categories', fontsize=12, fontweight='bold')
    ax1.grid(axis='y', alpha=0.3)
    
    # 2. Stress Change Scatter
    ax2 = axes[0, 1]
    colors_map = {'Rapidly Worsening': 'red', 'Worsening': 'orange', 'Stable': 'gray', 'Improving': 'green'}
    for category in trend_df['predictive_category'].unique():
        subset = trend_df[trend_df['predictive_category'] == category]
        ax2.scatter(subset['early_stress'], subset['late_stress'],
                   label=category, alpha=0.6, s=50, c=colors_map.get(category, 'gray'))
    ax2.plot([0, trend_df['early_stress'].max()], [0, trend_df['early_stress'].max()],
            'k--', alpha=0.3, label='No Change')
    ax2.set_xlabel('Early Period Stress Ratio', fontsize=11)
    ax2.set_ylabel('Late Period Stress Ratio', fontsize=11)
    ax2.set_title('Stress Trend Analysis\n(Above diagonal = worsening, below = improving)', fontsize=12, fontweight='bold')
    ax2.legend()
    ax2.grid(alpha=0.3)
    
    # 3. At-Risk Districts
    ax3 = axes[1, 0]
    at_risk = trend_df[trend_df['at_risk'] == True].head(15)
    if len(at_risk) > 0:
        at_risk['label'] = at_risk['district'] + ', ' + at_risk['state']
        ax3.barh(range(len(at_risk)), at_risk['stress_change_pct'], color='red', alpha=0.7)
        ax3.set_yticks(range(len(at_risk)))
        ax3.set_yticklabels(at_risk['label'], fontsize=8)
        ax3.set_xlabel('Stress Change Percentage', fontsize=11)
        ax3.set_title('Top 15 At-Risk Districts\n(Low stress but rapidly worsening)', fontsize=12, fontweight='bold')
        ax3.invert_yaxis()
        ax3.grid(axis='x', alpha=0.3)
    
    # 4. Rapidly Worsening Districts
    ax4 = axes[1, 1]
    rapidly_worsening = trend_df[trend_df['predictive_category'] == 'Rapidly Worsening'].head(15)
    if len(rapidly_worsening) > 0:
        rapidly_worsening['label'] = rapidly_worsening['district'] + ', ' + rapidly_worsening['state']
        ax4.barh(range(len(rapidly_worsening)), rapidly_worsening['stress_change_pct'], color='darkred', alpha=0.7)
        ax4.set_yticks(range(len(rapidly_worsening)))
        ax4.set_yticklabels(rapidly_worsening['label'], fontsize=8)
        ax4.set_xlabel('Stress Change Percentage', fontsize=11)
        ax4.set_title('Top 15 Rapidly Worsening Districts', fontsize=12, fontweight='bold')
        ax4.invert_yaxis()
        ax4.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'outputs', 'figures', 'predictive_indicators.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Predictive indicators chart saved to {output_path}")

def generate_all_enhanced_visualizations(enhanced_insights, output_dir):
    """Generate all enhanced visualizations."""
    os.makedirs(os.path.join(output_dir, 'outputs', 'figures'), exist_ok=True)
    
    print("\n" + "="*70)
    print("GENERATING ENHANCED VISUALIZATIONS")
    print("="*70)
    
    if 'age_patterns' in enhanced_insights:
        plot_age_group_analysis(enhanced_insights['age_patterns'], output_dir)
    
    if 'temporal_patterns' in enhanced_insights:
        plot_temporal_patterns(enhanced_insights['temporal_patterns'], output_dir)
    
    if 'efficiency' in enhanced_insights and not enhanced_insights['efficiency'].empty:
        plot_efficiency_metrics(enhanced_insights['efficiency'], output_dir)
    
    if 'update_breakdown' in enhanced_insights:
        plot_update_type_breakdown(enhanced_insights['update_breakdown'], output_dir)
    
    if 'clustering' in enhanced_insights:
        plot_geographic_clustering(enhanced_insights['clustering'], output_dir)
    
    if 'quality' in enhanced_insights:
        plot_service_quality(enhanced_insights['quality'], output_dir)
    
    if 'predictive' in enhanced_insights:
        plot_predictive_indicators(enhanced_insights['predictive'], output_dir)
    
    print("\n" + "="*70)
    print("ENHANCED VISUALIZATIONS COMPLETE")
    print("="*70)

