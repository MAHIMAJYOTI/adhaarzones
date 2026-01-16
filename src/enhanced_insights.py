"""
Enhanced Insights Generator - Winning-Level Analysis

This module generates comprehensive, competition-winning insights including:
- Age-group specific analysis
- Temporal pattern analysis (day-of-week, monthly trends)
- Efficiency and capacity metrics
- Update type breakdown analysis
- Geographic clustering
- Predictive indicators
- Service quality metrics
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

def analyze_age_group_patterns(df):
    """
    Analyze which age groups drive enrolment and update activity.
    
    Returns insights on age-specific patterns that can inform
    targeted policy interventions.
    """
    insights = {}
    
    # Check available age columns
    age_cols_enrol = [col for col in df.columns if col.startswith('age_') and 'demo' not in col and 'bio' not in col]
    age_cols_demo = [col for col in df.columns if col.startswith('demo_age_')]
    age_cols_bio = [col for col in df.columns if col.startswith('bio_age_')]
    
    if len(age_cols_enrol) > 0:
        # Age group enrolment totals
        age_enrol_totals = {}
        for col in age_cols_enrol:
            age_enrol_totals[col] = df[col].sum()
        
        insights['enrolment_by_age'] = age_enrol_totals
        insights['dominant_enrolment_age'] = max(age_enrol_totals, key=age_enrol_totals.get) if age_enrol_totals else None
    
    if len(age_cols_demo) > 0:
        # Age group demographic update totals
        age_demo_totals = {}
        for col in age_cols_demo:
            age_demo_totals[col] = df[col].sum()
        
        insights['demographic_updates_by_age'] = age_demo_totals
        insights['dominant_demo_update_age'] = max(age_demo_totals, key=age_demo_totals.get) if age_demo_totals else None
    
    if len(age_cols_bio) > 0:
        # Age group biometric update totals
        age_bio_totals = {}
        for col in age_cols_bio:
            age_bio_totals[col] = df[col].sum()
        
        insights['biometric_updates_by_age'] = age_bio_totals
        insights['dominant_bio_update_age'] = max(age_bio_totals, key=age_bio_totals.get) if age_bio_totals else None
    
    # Age-specific stress analysis
    if 'date' in df.columns:
        df['year_month'] = pd.to_datetime(df['date']).dt.to_period('M')
        
        # Calculate age-group specific stress ratios
        age_stress_ratios = {}
        for age_col in age_cols_enrol:
            age_name = age_col.replace('age_', '')
            demo_col = f'demo_{age_col}'
            bio_col = f'bio_{age_col}'
            
            if demo_col in df.columns and bio_col in df.columns:
                total_updates = df[demo_col].sum() + df[bio_col].sum()
                total_enrol = df[age_col].sum()
                if total_enrol > 0:
                    age_stress_ratios[age_name] = total_updates / total_enrol
        
        insights['age_specific_stress_ratios'] = age_stress_ratios
        if age_stress_ratios:
            insights['highest_stress_age_group'] = max(age_stress_ratios, key=age_stress_ratios.get)
    
    return insights

def analyze_temporal_patterns(df):
    """
    Analyze day-of-week, monthly, and seasonal patterns.
    
    Identifies temporal trends that can inform resource planning
    and operational scheduling.
    """
    if 'date' not in df.columns:
        return {}
    
    df['date'] = pd.to_datetime(df['date'])
    df['day_of_week'] = df['date'].dt.day_name()
    df['month'] = df['date'].dt.month
    df['month_name'] = df['date'].dt.strftime('%B')
    df['year'] = df['date'].dt.year
    df['quarter'] = df['date'].dt.quarter
    
    insights = {}
    
    # Day-of-week patterns
    dow_patterns = df.groupby('day_of_week').agg({
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum'
    }).reset_index()
    
    dow_patterns['total_updates'] = dow_patterns['total_demographic_updates'] + dow_patterns['total_biometric_updates']
    dow_patterns['dow_stress_ratio'] = dow_patterns['total_updates'] / (dow_patterns['total_enrolments'] + 1)
    
    insights['day_of_week_patterns'] = dow_patterns
    insights['busiest_day'] = dow_patterns.loc[dow_patterns['total_enrolments'].idxmax(), 'day_of_week'] if len(dow_patterns) > 0 else None
    insights['highest_stress_day'] = dow_patterns.loc[dow_patterns['dow_stress_ratio'].idxmax(), 'day_of_week'] if len(dow_patterns) > 0 else None
    
    # Monthly patterns
    monthly_patterns = df.groupby('month_name').agg({
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum'
    }).reset_index()
    
    monthly_patterns['total_updates'] = monthly_patterns['total_demographic_updates'] + monthly_patterns['total_biometric_updates']
    monthly_patterns['monthly_stress_ratio'] = monthly_patterns['total_updates'] / (monthly_patterns['total_enrolments'] + 1)
    
    insights['monthly_patterns'] = monthly_patterns
    insights['busiest_month'] = monthly_patterns.loc[monthly_patterns['total_enrolments'].idxmax(), 'month_name'] if len(monthly_patterns) > 0 else None
    insights['highest_stress_month'] = monthly_patterns.loc[monthly_patterns['monthly_stress_ratio'].idxmax(), 'month_name'] if len(monthly_patterns) > 0 else None
    
    # Quarterly trends
    quarterly_patterns = df.groupby('quarter').agg({
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum'
    }).reset_index()
    
    quarterly_patterns['total_updates'] = quarterly_patterns['total_demographic_updates'] + quarterly_patterns['total_biometric_updates']
    quarterly_patterns['quarterly_stress_ratio'] = quarterly_patterns['total_updates'] / (quarterly_patterns['total_enrolments'] + 1)
    
    insights['quarterly_patterns'] = quarterly_patterns
    
    return insights

def calculate_efficiency_metrics(df):
    """
    Calculate operational efficiency metrics for districts.
    
    Metrics include:
    - Enrolments per day
    - Updates per day
    - Service throughput
    - Capacity utilization
    """
    if 'date' not in df.columns:
        return {}
    
    district_efficiency = df.groupby(['state', 'district']).agg({
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum',
        'date': ['min', 'max', 'nunique']
    }).reset_index()
    
    district_efficiency.columns = ['state', 'district', 'total_enrolments', 'total_demographic_updates', 
                                   'total_biometric_updates', 'first_date', 'last_date', 'active_days']
    
    district_efficiency['total_updates'] = district_efficiency['total_demographic_updates'] + district_efficiency['total_biometric_updates']
    district_efficiency['enrolments_per_day'] = district_efficiency['total_enrolments'] / (district_efficiency['active_days'] + 1)
    district_efficiency['updates_per_day'] = district_efficiency['total_updates'] / (district_efficiency['active_days'] + 1)
    district_efficiency['service_throughput'] = (district_efficiency['total_enrolments'] + district_efficiency['total_updates']) / (district_efficiency['active_days'] + 1)
    district_efficiency['efficiency_score'] = district_efficiency['total_enrolments'] / (district_efficiency['total_updates'] + 1)
    
    # Capacity utilization (high volume districts)
    district_efficiency['capacity_category'] = pd.cut(
        district_efficiency['service_throughput'],
        bins=[0, 100, 500, 1000, float('inf')],
        labels=['Low Capacity', 'Medium Capacity', 'High Capacity', 'Very High Capacity']
    )
    
    return district_efficiency

def analyze_update_type_breakdown(df):
    """
    Analyze the breakdown between demographic and biometric updates.
    
    Helps identify whether stress is driven by address/name changes
    (demographic) or biometric quality issues.
    """
    district_updates = df.groupby(['state', 'district']).agg({
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum',
        'total_enrolments': 'sum'
    }).reset_index()
    
    district_updates['total_updates'] = district_updates['total_demographic_updates'] + district_updates['total_biometric_updates']
    district_updates['demo_pct'] = (district_updates['total_demographic_updates'] / (district_updates['total_updates'] + 1)) * 100
    district_updates['bio_pct'] = (district_updates['total_biometric_updates'] / (district_updates['total_updates'] + 1)) * 100
    district_updates['update_type_dominance'] = district_updates.apply(
        lambda row: 'Demographic' if row['demo_pct'] > 60 else ('Biometric' if row['bio_pct'] > 60 else 'Mixed'),
        axis=1
    )
    
    # Overall statistics
    total_demo = district_updates['total_demographic_updates'].sum()
    total_bio = district_updates['total_biometric_updates'].sum()
    total_all = total_demo + total_bio
    
    insights = {
        'district_breakdown': district_updates,
        'overall_demo_pct': (total_demo / (total_all + 1)) * 100,
        'overall_bio_pct': (total_bio / (total_all + 1)) * 100,
        'demo_dominant_districts': len(district_updates[district_updates['update_type_dominance'] == 'Demographic']),
        'bio_dominant_districts': len(district_updates[district_updates['update_type_dominance'] == 'Biometric']),
        'mixed_districts': len(district_updates[district_updates['update_type_dominance'] == 'Mixed'])
    }
    
    return insights

def analyze_geographic_clustering(df):
    """
    Analyze geographic clustering of stress zones.
    
    Identifies whether stressed districts cluster together,
    suggesting regional infrastructure or policy issues.
    """
    district_stats = df.groupby(['state', 'district']).agg({
        'service_stress_ratio': 'mean',
        'stress_category': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown'
    }).reset_index()
    
    # State-level clustering
    state_clustering = district_stats.groupby('state').agg({
        'service_stress_ratio': ['mean', 'std'],
        'stress_category': lambda x: (x == 'High Stress').sum()
    }).reset_index()
    
    state_clustering.columns = ['state', 'avg_stress', 'stress_std', 'high_stress_count']
    state_clustering['clustering_score'] = state_clustering['high_stress_count'] / (state_clustering['avg_stress'] + 1)
    state_clustering = state_clustering.sort_values('clustering_score', ascending=False)
    
    # Identify states with high clustering (many high-stress districts)
    high_cluster_states = state_clustering[state_clustering['high_stress_count'] >= 3]
    
    insights = {
        'state_clustering': state_clustering,
        'high_cluster_states': high_cluster_states,
        'most_clustered_state': state_clustering.iloc[0]['state'] if len(state_clustering) > 0 else None
    }
    
    return insights

def calculate_service_quality_indicators(df):
    """
    Calculate service quality indicators.
    
    Metrics that indicate data quality, process efficiency,
    and service delivery quality.
    """
    district_quality = df.groupby(['state', 'district']).agg({
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum'
    }).reset_index()
    
    district_quality['total_updates'] = district_quality['total_demographic_updates'] + district_quality['total_biometric_updates']
    
    # Quality indicators
    district_quality['update_rate'] = district_quality['total_updates'] / (district_quality['total_enrolments'] + 1)
    district_quality['bio_update_rate'] = district_quality['total_biometric_updates'] / (district_quality['total_enrolments'] + 1)
    district_quality['demo_update_rate'] = district_quality['total_demographic_updates'] / (district_quality['total_enrolments'] + 1)
    
    # Quality categories
    district_quality['quality_category'] = pd.cut(
        district_quality['update_rate'],
        bins=[0, 0.1, 0.3, 0.5, float('inf')],
        labels=['Excellent', 'Good', 'Fair', 'Needs Improvement']
    )
    
    # High biometric update rate suggests quality issues at enrolment
    district_quality['bio_quality_flag'] = district_quality['bio_update_rate'] > 0.2
    
    insights = {
        'district_quality': district_quality,
        'excellent_quality_districts': len(district_quality[district_quality['quality_category'] == 'Excellent']),
        'needs_improvement_districts': len(district_quality[district_quality['quality_category'] == 'Needs Improvement']),
        'high_bio_update_districts': len(district_quality[district_quality['bio_quality_flag'] == True])
    }
    
    return insights

def generate_predictive_indicators(df):
    """
    Generate indicators that can help predict future stress.
    
    Identifies districts at risk of developing stress based on
    current trends and patterns.
    """
    if 'date' not in df.columns:
        return {}
    
    df['date'] = pd.to_datetime(df['date'])
    
    # Split data into early and late periods
    date_median = df['date'].median()
    early_period = df[df['date'] < date_median]
    late_period = df[df['date'] >= date_median]
    
    # Calculate trend indicators
    district_trends = early_period.groupby(['state', 'district']).agg({
        'service_stress_ratio': 'mean'
    }).reset_index()
    district_trends.columns = ['state', 'district', 'early_stress']
    
    late_trends = late_period.groupby(['state', 'district']).agg({
        'service_stress_ratio': 'mean'
    }).reset_index()
    late_trends.columns = ['state', 'district', 'late_stress']
    
    trend_analysis = district_trends.merge(late_trends, on=['state', 'district'], how='outer')
    trend_analysis['stress_change'] = trend_analysis['late_stress'] - trend_analysis['early_stress']
    trend_analysis['stress_change_pct'] = ((trend_analysis['late_stress'] - trend_analysis['early_stress']) / (trend_analysis['early_stress'] + 1)) * 100
    
    # Predictive categories
    trend_analysis['predictive_category'] = trend_analysis.apply(
        lambda row: 'Rapidly Worsening' if row['stress_change_pct'] > 50 else
                    ('Worsening' if row['stress_change_pct'] > 10 else
                     ('Stable' if abs(row['stress_change_pct']) <= 10 else
                      ('Improving' if row['stress_change_pct'] < -10 else 'Unknown'))),
        axis=1
    )
    
    # At-risk districts (currently low stress but worsening)
    trend_analysis['at_risk'] = (trend_analysis['early_stress'] < 10) & (trend_analysis['stress_change_pct'] > 20)
    
    insights = {
        'trend_analysis': trend_analysis,
        'rapidly_worsening': len(trend_analysis[trend_analysis['predictive_category'] == 'Rapidly Worsening']),
        'at_risk_districts': len(trend_analysis[trend_analysis['at_risk'] == True]),
        'improving_districts': len(trend_analysis[trend_analysis['predictive_category'] == 'Improving'])
    }
    
    return insights

def run_enhanced_insights(df, output_dir='.'):
    """
    Main function to generate all enhanced insights.
    
    This creates comprehensive, competition-winning insights that
    demonstrate analytical depth and policy relevance.
    """
    print("\n" + "="*70)
    print("ENHANCED INSIGHTS GENERATION - WINNING-LEVEL ANALYSIS")
    print("="*70)
    
    os.makedirs(os.path.join(output_dir, 'outputs', 'tables'), exist_ok=True)
    
    all_insights = {}
    
    # 1. Age Group Analysis
    print("\n1. Analyzing Age Group Patterns...")
    age_insights = analyze_age_group_patterns(df)
    all_insights['age_patterns'] = age_insights
    if age_insights:
        age_df = pd.DataFrame([age_insights])
        age_df.to_csv(os.path.join(output_dir, 'outputs', 'tables', 'age_group_analysis.csv'), index=False)
        print(f"   ✓ Age group analysis complete")
        if 'highest_stress_age_group' in age_insights:
            print(f"   ✓ Highest stress age group: {age_insights['highest_stress_age_group']}")
    
    # 2. Temporal Patterns
    print("\n2. Analyzing Temporal Patterns (Day-of-Week, Monthly)...")
    temporal_insights = analyze_temporal_patterns(df)
    all_insights['temporal_patterns'] = temporal_insights
    if temporal_insights:
        if 'day_of_week_patterns' in temporal_insights:
            temporal_insights['day_of_week_patterns'].to_csv(
                os.path.join(output_dir, 'outputs', 'tables', 'day_of_week_patterns.csv'), index=False)
        if 'monthly_patterns' in temporal_insights:
            temporal_insights['monthly_patterns'].to_csv(
                os.path.join(output_dir, 'outputs', 'tables', 'monthly_patterns.csv'), index=False)
        print(f"   ✓ Temporal analysis complete")
        if 'busiest_day' in temporal_insights:
            print(f"   ✓ Busiest day: {temporal_insights['busiest_day']}")
        if 'highest_stress_month' in temporal_insights:
            print(f"   ✓ Highest stress month: {temporal_insights['highest_stress_month']}")
    
    # 3. Efficiency Metrics
    print("\n3. Calculating Efficiency Metrics...")
    efficiency_metrics = calculate_efficiency_metrics(df)
    all_insights['efficiency'] = efficiency_metrics
    if not efficiency_metrics.empty:
        efficiency_metrics.to_csv(
            os.path.join(output_dir, 'outputs', 'tables', 'district_efficiency_metrics.csv'), index=False)
        print(f"   ✓ Efficiency metrics calculated for {len(efficiency_metrics)} districts")
        print(f"   ✓ Top efficient district: {efficiency_metrics.nlargest(1, 'efficiency_score')['district'].values[0] if len(efficiency_metrics) > 0 else 'N/A'}")
    
    # 4. Update Type Breakdown
    print("\n4. Analyzing Update Type Breakdown...")
    update_breakdown = analyze_update_type_breakdown(df)
    all_insights['update_breakdown'] = update_breakdown
    if update_breakdown:
        update_breakdown['district_breakdown'].to_csv(
            os.path.join(output_dir, 'outputs', 'tables', 'update_type_breakdown.csv'), index=False)
        print(f"   ✓ Update breakdown complete")
        print(f"   ✓ Demographic-dominant districts: {update_breakdown.get('demo_dominant_districts', 0)}")
        print(f"   ✓ Biometric-dominant districts: {update_breakdown.get('bio_dominant_districts', 0)}")
    
    # 5. Geographic Clustering
    print("\n5. Analyzing Geographic Clustering...")
    clustering = analyze_geographic_clustering(df)
    all_insights['clustering'] = clustering
    if clustering:
        clustering['state_clustering'].to_csv(
            os.path.join(output_dir, 'outputs', 'tables', 'geographic_clustering.csv'), index=False)
        print(f"   ✓ Clustering analysis complete")
        if clustering.get('most_clustered_state'):
            print(f"   ✓ Most clustered state: {clustering['most_clustered_state']}")
    
    # 6. Service Quality Indicators
    print("\n6. Calculating Service Quality Indicators...")
    quality_indicators = calculate_service_quality_indicators(df)
    all_insights['quality'] = quality_indicators
    if quality_indicators:
        quality_indicators['district_quality'].to_csv(
            os.path.join(output_dir, 'outputs', 'tables', 'service_quality_indicators.csv'), index=False)
        print(f"   ✓ Quality indicators calculated")
        print(f"   ✓ Excellent quality districts: {quality_indicators.get('excellent_quality_districts', 0)}")
        print(f"   ✓ Districts needing improvement: {quality_indicators.get('needs_improvement_districts', 0)}")
    
    # 7. Predictive Indicators
    print("\n7. Generating Predictive Indicators...")
    predictive = generate_predictive_indicators(df)
    all_insights['predictive'] = predictive
    if predictive:
        predictive['trend_analysis'].to_csv(
            os.path.join(output_dir, 'outputs', 'tables', 'predictive_indicators.csv'), index=False)
        print(f"   ✓ Predictive analysis complete")
        print(f"   ✓ Rapidly worsening districts: {predictive.get('rapidly_worsening', 0)}")
        print(f"   ✓ At-risk districts: {predictive.get('at_risk_districts', 0)}")
    
    print("\n" + "="*70)
    print("ENHANCED INSIGHTS GENERATION COMPLETE")
    print("="*70)
    
    return all_insights

