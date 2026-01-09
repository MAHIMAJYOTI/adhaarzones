"""
Policy Action Mapping Module

Purpose: Translate analytical results into clear, actionable UIDAI policy recommendations.
This module creates a static mapping table that connects stress categories to recommended actions.

Policy Relevance: Provides clear guidance for UIDAI officials on what actions to take
based on stress classification, making the analysis immediately actionable.
"""

import pandas as pd
import os

def create_policy_action_mapping():
    """
    Create static policy action mapping table.
    
    This mapping translates stress categories into recommended UIDAI actions.
    It is based on policy logic, not machine learning.
    
    UIDAI Value: Provides clear, actionable guidance for each stress level:
    - Low Stress: Routine operations
    - Moderate Stress: Targeted interventions
    - High Stress: Urgent resource deployment
    
    Returns:
    --------
    pd.DataFrame : Policy action mapping table
    """
    mapping_data = [
        {
            'stress_category': 'Low Stress',
            'stress_description': 'Below average update-to-enrolment ratio',
            'recommended_action': 'Routine monitoring',
            'action_details': (
                'Continue standard operations. Monitor for any changes in patterns. '
                'Maintain baseline service quality. No immediate intervention required.'
            ),
            'resource_priority': 'Low',
            'timeline': 'Ongoing'
        },
        {
            'stress_category': 'Moderate Stress',
            'stress_description': 'Average to moderately elevated update-to-enrolment ratio',
            'recommended_action': 'Targeted update/enrolment camps',
            'action_details': (
                'Organize targeted camps to address update backlogs. '
                'Focus on districts with specific demographic or biometric update needs. '
                'Consider mobile units for remote areas. Review data quality processes.'
            ),
            'resource_priority': 'Medium',
            'timeline': 'Within 1-2 months'
        },
        {
            'stress_category': 'High Stress',
            'stress_description': 'Significantly elevated update-to-enrolment ratio',
            'recommended_action': 'Mobile units, audit biometric quality',
            'action_details': (
                'Deploy mobile enrolment/update units immediately. '
                'Conduct audit of biometric capture quality at enrolment centers. '
                'Investigate root causes (data quality, infrastructure, demographic churn). '
                'Consider temporary resource augmentation. Review and improve enrolment processes.'
            ),
            'resource_priority': 'High',
            'timeline': 'Immediate (within 2 weeks)'
        }
    ]
    
    mapping_df = pd.DataFrame(mapping_data)
    
    return mapping_df

def create_enhanced_policy_mapping(stress_stats_df=None, persistence_df=None, trend_df=None):
    """
    Create enhanced policy mapping with district-specific recommendations.
    
    This combines the base policy mapping with actual district data to provide
    more specific recommendations based on persistence and trends.
    
    Parameters:
    -----------
    stress_stats_df : pd.DataFrame, optional
        District-level stress statistics
    persistence_df : pd.DataFrame, optional
        Stress persistence analysis results
    trend_df : pd.DataFrame, optional
        Temporal trend analysis results
    
    Returns:
    --------
    pd.DataFrame : Enhanced policy recommendations per district
    """
    # Start with base mapping
    base_mapping = create_policy_action_mapping()
    
    # If no district data provided, return base mapping only
    if stress_stats_df is None:
        return base_mapping
    
    # Create district-specific recommendations
    district_recommendations = []
    
    # Merge available data
    district_data = stress_stats_df.copy()
    
    if persistence_df is not None:
        district_data = district_data.merge(
            persistence_df[['state', 'district', 'persistence_category', 'stress_persistence']],
            on=['state', 'district'],
            how='left'
        )
    
    if trend_df is not None:
        district_data = district_data.merge(
            trend_df[['state', 'district', 'trend_category', 'stress_delta']],
            on=['state', 'district'],
            how='left'
        )
    
    # Generate recommendations for each district
    for _, row in district_data.iterrows():
        stress_cat = row.get('stress_category', 'Unknown')
        
        # Base recommendation from category
        base_rec = base_mapping[base_mapping['stress_category'] == stress_cat]
        if len(base_rec) > 0:
            base_action = base_rec.iloc[0]['recommended_action']
            base_details = base_rec.iloc[0]['action_details']
        else:
            base_action = 'Review and assess'
            base_details = 'Requires further analysis'
        
        # Enhance based on persistence
        persistence_cat = row.get('persistence_category', '')
        persistence_score = row.get('stress_persistence', 0)
        
        if pd.notna(persistence_cat):
            if persistence_cat == 'Persistent Stress':
                base_action += ' + Long-term infrastructure investment'
                base_details += ' This district shows persistent stress requiring sustained intervention.'
            elif persistence_cat == 'Intermittent Stress':
                base_details += ' Monitor closely as stress is intermittent.'
        
        # Enhance based on trend
        trend_cat = row.get('trend_category', '')
        stress_delta = row.get('stress_delta', 0)
        
        if pd.notna(trend_cat):
            if 'Worsening' in trend_cat:
                base_action += ' + Urgent attention (trend worsening)'
                base_details += f' Stress is {trend_cat.lower()}, requiring immediate intervention.'
            elif 'Improving' in trend_cat:
                base_details += f' Positive trend observed ({trend_cat.lower()}), continue current approach.'
        
        # Determine priority
        priority = 'Low'
        if stress_cat == 'High Stress':
            priority = 'High'
        elif stress_cat == 'Moderate Stress':
            priority = 'Medium'
        
        # Adjust priority based on persistence and trend
        if persistence_cat == 'Persistent Stress':
            priority = 'High'
        if 'Worsening' in str(trend_cat):
            priority = 'High'
        
        district_recommendations.append({
            'state': row.get('state', ''),
            'district': row.get('district', ''),
            'stress_category': stress_cat,
            'stress_ratio': row.get('district_stress_ratio', row.get('service_stress_ratio', 0)),
            'persistence_category': persistence_cat if pd.notna(persistence_cat) else 'N/A',
            'trend_category': trend_cat if pd.notna(trend_cat) else 'N/A',
            'recommended_action': base_action,
            'action_details': base_details,
            'priority': priority
        })
    
    recommendations_df = pd.DataFrame(district_recommendations)
    
    # Sort by priority and stress ratio
    priority_order = {'High': 3, 'Medium': 2, 'Low': 1}
    recommendations_df['priority_num'] = recommendations_df['priority'].map(priority_order)
    recommendations_df = recommendations_df.sort_values(
        ['priority_num', 'stress_ratio'],
        ascending=[False, False]
    )
    recommendations_df = recommendations_df.drop('priority_num', axis=1)
    
    return recommendations_df

def save_policy_mapping(base_mapping, enhanced_mapping, output_dir):
    """
    Save policy mapping tables to CSV files.
    
    Parameters:
    -----------
    base_mapping : pd.DataFrame
        Base policy action mapping
    enhanced_mapping : pd.DataFrame
        Enhanced district-specific recommendations
    output_dir : str
        Directory to save files
    """
    # Ensure we're using outputs/tables directory
    tables_dir = os.path.join(output_dir, 'outputs', 'tables')
    os.makedirs(tables_dir, exist_ok=True)
    
    # Save base mapping
    base_csv = os.path.join(tables_dir, 'policy_action_mapping.csv')
    try:
        base_mapping.to_csv(base_csv, index=False)
        print(f"Base policy mapping saved to {base_csv}")
    except PermissionError:
        print(f"Warning: Could not save {base_csv} - file may be open in another program")
        print("Please close the file and run again, or the file will be saved on next run")
    
    # Save enhanced mapping if available
    if enhanced_mapping is not None and not enhanced_mapping.empty:
        enhanced_csv = os.path.join(tables_dir, 'policy_action_recommendations.csv')
        try:
            enhanced_mapping.to_csv(enhanced_csv, index=False)
            print(f"Enhanced policy recommendations saved to {enhanced_csv}")
        except PermissionError:
            print(f"Warning: Could not save {enhanced_csv} - file may be open in another program")
            print("Please close the file and run again, or the file will be saved on next run")
        
        # Print summary
        print(f"\nPolicy Recommendations Summary:")
        print(f"Total districts with recommendations: {len(enhanced_mapping)}")
        print(f"\nPriority Distribution:")
        print(enhanced_mapping['priority'].value_counts())
        
        print(f"\nTop 10 High Priority Districts:")
        top_priority = enhanced_mapping[enhanced_mapping['priority'] == 'High'].head(10)
        if len(top_priority) > 0:
            print(top_priority[['state', 'district', 'stress_category', 'recommended_action']].to_string(index=False))
        else:
            print("No high priority districts identified.")

def run_policy_mapping_analysis(stress_stats_df=None, persistence_df=None, trend_df=None, output_dir='.'):
    """
    Main function to create and save policy action mappings.
    
    This analysis provides actionable recommendations for UIDAI.
    
    Outputs:
    --------
    - Base policy action mapping CSV
    - Enhanced district-specific recommendations CSV (if district data provided)
    - Summary statistics (printed to console)
    """
    print("\n" + "="*60)
    print("POLICY ACTION MAPPING")
    print("="*60)
    print("Creating actionable policy recommendations...")
    
    # Create base mapping
    base_mapping = create_policy_action_mapping()
    
    print("\nBase Policy Action Mapping:")
    print(base_mapping[['stress_category', 'recommended_action', 'resource_priority', 'timeline']].to_string(index=False))
    
    # Create enhanced mapping if district data available
    enhanced_mapping = None
    if stress_stats_df is not None:
        enhanced_mapping = create_enhanced_policy_mapping(
            stress_stats_df,
            persistence_df,
            trend_df
        )
    
    # Save mappings
    save_policy_mapping(base_mapping, enhanced_mapping, output_dir)
    
    print("\n" + "="*60)
    print("Policy Action Mapping Complete")
    print("="*60)
    print("\nThese mappings provide clear, actionable guidance for UIDAI officials.")
    print("Use the base mapping for general policy, and enhanced mapping for district-specific actions.")


