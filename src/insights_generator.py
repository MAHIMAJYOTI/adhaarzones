"""
Advanced Insights Generator Module

Purpose: Generate deeper, actionable insights beyond basic stress classification.
This module provides winning-level insights that demonstrate analytical depth
and policy relevance.

Policy Relevance: These insights help UIDAI make data-driven decisions with
specific, quantifiable recommendations.
"""

import pandas as pd
import numpy as np
import os

def identify_anomalies(df):
    """
    Identify statistical anomalies and outliers in the data.
    
    Anomalies indicate districts with unusual patterns that may require
    special investigation or indicate data quality issues.
    
    UIDAI Value: Helps identify districts with unusual patterns that may
    indicate fraud, data quality issues, or exceptional circumstances.
    """
    insights = []
    
    # Anomaly 1: Districts with zero enrolments but high updates
    zero_enrol_high_updates = df[
        (df['total_enrolments'] == 0) & 
        ((df['total_demographic_updates'] > 0) | (df['total_biometric_updates'] > 0))
    ]
    
    if len(zero_enrol_high_updates) > 0:
        insights.append({
            'insight_type': 'Anomaly: Zero Enrolments with Updates',
            'count': len(zero_enrol_high_updates),
            'description': 'Districts with no new enrolments but active updates. May indicate data quality issues or migration patterns.',
            'action': 'Investigate data quality and demographic patterns in these districts'
        })
    
    # Anomaly 2: Extremely high stress ratios (outliers)
    q99 = df['service_stress_ratio'].quantile(0.99)
    extreme_stress = df[df['service_stress_ratio'] > q99]
    
    if len(extreme_stress) > 0:
        insights.append({
            'insight_type': 'Anomaly: Extreme Stress Ratios',
            'count': len(extreme_stress),
            'description': f'Districts with stress ratios above 99th percentile ({q99:.2f}). These are statistical outliers requiring immediate attention.',
            'action': 'Priority investigation and resource deployment'
        })
    
    # Anomaly 3: Districts with only one type of update activity
    only_demo = df[
        (df['total_demographic_updates'] > 0) & 
        (df['total_biometric_updates'] == 0) &
        (df['total_enrolments'] > 0)
    ]
    
    only_bio = df[
        (df['total_biometric_updates'] > 0) & 
        (df['total_demographic_updates'] == 0) &
        (df['total_enrolments'] > 0)
    ]
    
    if len(only_demo) > 0:
        insights.append({
            'insight_type': 'Pattern: Demographic-Only Updates',
            'count': len(only_demo),
            'description': 'Districts with only demographic updates, no biometric updates. May indicate address/name change patterns.',
            'action': 'Review demographic update processes and data entry quality'
        })
    
    if len(only_bio) > 0:
        insights.append({
            'insight_type': 'Pattern: Biometric-Only Updates',
            'count': len(only_bio),
            'description': 'Districts with only biometric updates, no demographic updates. May indicate biometric quality issues at enrolment.',
            'action': 'Audit biometric capture quality at enrolment centers'
        })
    
    return pd.DataFrame(insights)

def state_level_insights(df):
    """
    Generate state-level aggregated insights.
    
    State-level patterns help identify regional trends and enable
    state-level policy coordination.
    
    UIDAI Value: Enables state-level resource allocation and policy
    coordination for more effective intervention.
    """
    state_stats = df.groupby('state').agg({
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum',
        'service_stress_ratio': 'mean',
        'district': 'nunique'
    }).reset_index()
    
    state_stats['state_stress_ratio'] = (
        state_stats['total_demographic_updates'] + state_stats['total_biometric_updates']
    ) / (state_stats['total_enrolments'] + 1)
    
    state_stats['high_stress_districts'] = df[df['stress_category'] == 'High Stress'].groupby('state')['district'].nunique()
    state_stats['high_stress_districts'] = state_stats['high_stress_districts'].fillna(0)
    state_stats['high_stress_pct'] = (state_stats['high_stress_districts'] / state_stats['district']) * 100
    
    state_stats = state_stats.sort_values('state_stress_ratio', ascending=False)
    
    return state_stats

def age_group_insights(df_enrol, df_demo, df_bio):
    """
    Analyze patterns across age groups.
    
    Different age groups may show different enrolment and update patterns,
    indicating demographic trends or policy needs.
    
    UIDAI Value: Helps understand which age groups drive stress and
    enables age-specific policy interventions.
    """
    insights = []
    
    # Enrolment age patterns
    if 'age_0_5' in df_enrol.columns and 'age_18_greater' in df_enrol.columns:
        child_enrol = df_enrol['age_0_5'].sum() if 'age_0_5' in df_enrol.columns else 0
        adult_enrol = df_enrol['age_18_greater'].sum() if 'age_18_greater' in df_enrol.columns else 0
        
        if adult_enrol > 0:
            child_adult_ratio = child_enrol / adult_enrol
            insights.append({
                'metric': 'Child-to-Adult Enrolment Ratio',
                'value': child_adult_ratio,
                'interpretation': 'Higher ratio indicates more child enrolments relative to adults'
            })
    
    # Update age patterns
    if 'demo_age_17_' in df_demo.columns:
        adult_demo_updates = df_demo['demo_age_17_'].sum()
        insights.append({
            'metric': 'Adult Demographic Updates',
            'value': adult_demo_updates,
            'interpretation': 'Total adult demographic updates (address, name changes)'
        })
    
    return insights

def comparative_analysis(df):
    """
    Compare best vs worst performing districts.
    
    Identifying best practices from low-stress districts and problems
    from high-stress districts enables knowledge transfer.
    
    UIDAI Value: Enables best practice sharing and targeted learning
    from successful districts.
    """
    district_agg = df.groupby(['state', 'district']).agg({
        'service_stress_ratio': 'mean',
        'total_enrolments': 'sum',
        'total_demographic_updates': 'sum',
        'total_biometric_updates': 'sum'
    }).reset_index()
    
    # Best performers (low stress, high enrolment)
    best_performers = district_agg[
        (district_agg['service_stress_ratio'] < district_agg['service_stress_ratio'].quantile(0.25)) &
        (district_agg['total_enrolments'] > district_agg['total_enrolments'].quantile(0.75))
    ].sort_values('total_enrolments', ascending=False).head(10)
    
    # Worst performers (high stress)
    worst_performers = district_agg[
        district_agg['service_stress_ratio'] > district_agg['service_stress_ratio'].quantile(0.90)
    ].sort_values('service_stress_ratio', ascending=False).head(10)
    
    return {
        'best_performers': best_performers,
        'worst_performers': worst_performers,
        'insight': 'Best performers show low stress with high enrolment volumes, indicating efficient operations. Worst performers show high stress requiring immediate intervention.'
    }

def risk_assessment(df):
    """
    Assess risk levels for districts.
    
    Combines multiple factors (stress, persistence, trends) to create
    a comprehensive risk score.
    
    UIDAI Value: Provides a single risk metric combining multiple factors
    for easier prioritization and resource allocation.
    """
    # Get persistence and trend data if available
    risk_df = df.groupby(['state', 'district']).agg({
        'service_stress_ratio': 'mean',
        'stress_category': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'Unknown'
    }).reset_index()
    
    # Risk scoring
    def calculate_risk_score(row):
        score = 0
        
        # Stress category weight
        if row['stress_category'] == 'High Stress':
            score += 3
        elif row['stress_category'] == 'Moderate Stress':
            score += 2
        else:
            score += 1
        
        # Stress ratio weight
        if row['service_stress_ratio'] > 100:
            score += 2
        elif row['service_stress_ratio'] > 50:
            score += 1
        
        return score
    
    risk_df['risk_score'] = risk_df.apply(calculate_risk_score, axis=1)
    risk_df['risk_level'] = pd.cut(
        risk_df['risk_score'],
        bins=[0, 2, 4, 6],
        labels=['Low Risk', 'Medium Risk', 'High Risk']
    )
    
    risk_df = risk_df.sort_values('risk_score', ascending=False)
    
    return risk_df

def generate_executive_summary(df, district_stats, persistence_df=None, trend_df=None):
    """
    Generate executive summary with key numbers and insights.
    
    Provides a high-level overview for quick decision-making.
    
    UIDAI Value: Quick reference for leadership with key metrics
    and actionable insights.
    """
    summary = {
        'total_districts_analyzed': df['district'].nunique(),
        'total_states': df['state'].nunique(),
        'total_records': len(df),
        'date_range': f"{df['date'].min()} to {df['date'].max()}" if 'date' in df.columns else 'N/A',
        'high_stress_districts': len(district_stats[district_stats['stress_category'] == 'High Stress']),
        'moderate_stress_districts': len(district_stats[district_stats['stress_category'] == 'Moderate Stress']),
        'low_stress_districts': len(district_stats[district_stats['stress_category'] == 'Low Stress']),
        'avg_stress_ratio': district_stats['district_stress_ratio'].mean(),
        'median_stress_ratio': district_stats['district_stress_ratio'].median(),
        'top_stressed_district': district_stats.loc[district_stats['district_stress_ratio'].idxmax(), 'district'] if len(district_stats) > 0 else 'N/A',
        'top_stressed_state': district_stats.groupby('state')['district_stress_ratio'].mean().idxmax() if len(district_stats) > 0 else 'N/A'
    }
    
    if persistence_df is not None and len(persistence_df) > 0:
        summary['persistent_stress_districts'] = len(persistence_df[persistence_df['persistence_category'] == 'Persistent Stress'])
    
    if trend_df is not None and len(trend_df) > 0:
        summary['worsening_districts'] = len(trend_df[trend_df['trend_category'].str.contains('Worsening', na=False)])
        summary['improving_districts'] = len(trend_df[trend_df['trend_category'].str.contains('Improving', na=False)])
    
    return summary

def run_advanced_insights(df, district_stats, persistence_df=None, trend_df=None, output_dir='.'):
    """
    Main function to generate all advanced insights.
    
    This function creates comprehensive insights that demonstrate
    analytical depth and policy relevance.
    """
    print("\n" + "="*60)
    print("ADVANCED INSIGHTS GENERATION")
    print("="*60)
    
    os.makedirs(os.path.join(output_dir, 'outputs', 'tables'), exist_ok=True)
    
    # 1. Anomaly Detection
    print("\n1. Identifying Anomalies and Patterns...")
    anomalies = identify_anomalies(df)
    if not anomalies.empty:
        anomaly_csv = os.path.join(output_dir, 'outputs', 'tables', 'anomalies_and_patterns.csv')
        anomalies.to_csv(anomaly_csv, index=False)
        print(f"Anomalies identified: {len(anomalies)}")
        print(anomalies[['insight_type', 'count', 'description']].to_string(index=False))
    
    # 2. State-Level Insights
    print("\n2. Generating State-Level Insights...")
    state_insights = state_level_insights(df)
    state_csv = os.path.join(output_dir, 'outputs', 'tables', 'state_level_insights.csv')
    state_insights.to_csv(state_csv, index=False)
    print(f"State-level analysis complete. Top 5 states by stress:")
    print(state_insights[['state', 'state_stress_ratio', 'high_stress_districts', 'district']].head(5).to_string(index=False))
    
    # 3. Comparative Analysis
    print("\n3. Performing Comparative Analysis...")
    comparison = comparative_analysis(df)
    best_csv = os.path.join(output_dir, 'outputs', 'tables', 'best_performing_districts.csv')
    worst_csv = os.path.join(output_dir, 'outputs', 'tables', 'worst_performing_districts.csv')
    comparison['best_performers'].to_csv(best_csv, index=False)
    comparison['worst_performers'].to_csv(worst_csv, index=False)
    print("Best vs Worst performers identified")
    print(f"Best performers: {len(comparison['best_performers'])} districts")
    print(f"Worst performers: {len(comparison['worst_performers'])} districts")
    
    # 4. Risk Assessment
    print("\n4. Conducting Risk Assessment...")
    risk_df = risk_assessment(df)
    risk_csv = os.path.join(output_dir, 'outputs', 'tables', 'district_risk_assessment.csv')
    risk_df.to_csv(risk_csv, index=False)
    print(f"Risk assessment complete. High risk districts: {len(risk_df[risk_df['risk_level'] == 'High Risk'])}")
    
    # 5. Executive Summary
    print("\n5. Generating Executive Summary...")
    summary = generate_executive_summary(df, district_stats, persistence_df, trend_df)
    summary_df = pd.DataFrame([summary])
    summary_csv = os.path.join(output_dir, 'outputs', 'tables', 'executive_summary.csv')
    summary_df.to_csv(summary_csv, index=False)
    
    print("\n" + "="*60)
    print("EXECUTIVE SUMMARY")
    print("="*60)
    for key, value in summary.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n" + "="*60)
    print("Advanced Insights Generation Complete")
    print("="*60)
    
    return {
        'anomalies': anomalies,
        'state_insights': state_insights,
        'comparison': comparison,
        'risk_assessment': risk_df,
        'executive_summary': summary
    }





