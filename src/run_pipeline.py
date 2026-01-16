import os
import sys
import pandas as pd

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.loader import extract_zip, load_dataset, get_data_paths
from src.preprocessing import preprocess_packet, clean_column_names
from src.feature_engineering import create_features
from src.analysis import run_analysis, compute_district_statistics
from src.model import train_stress_model, evaluate_model, save_model
from src.visualization import set_style, plot_stress_distribution, plot_top_districts, plot_time_series, plot_feature_importance
# Enhancement modules
from src.analysis_drivers import run_stress_driver_analysis
from src.stress_stability import run_stress_stability_analysis
from src.temporal_trends import run_temporal_trend_analysis
from src.policy_mapping import run_policy_mapping_analysis
# Advanced insights (winning-level analysis)
from src.insights_generator import run_advanced_insights
from src.advanced_visualizations import generate_all_advanced_visualizations
# Enhanced insights (competition-winning analysis)
from src.enhanced_insights import run_enhanced_insights
from src.enhanced_visualizations import generate_all_enhanced_visualizations

def main():
    print("--- STARTING PIPELINE ---")
    
    # 1. SETUP & LOAD
    paths = get_data_paths()
    for key in ['enrolment', 'demographic', 'biometric']:
        extract_zip(paths[key], paths['output_dirs'][key])
        
    print("\n--- LOADING & PREPROCESSING ---")
    
    def get_metrics(df, keywords=['age']):
        """Helper function to find metric columns dynamically."""
        return [c for c in df.columns if any(k in c for k in keywords) and 'date' not in c and 'state' not in c and 'district' not in c]

    # Enrolment
    df_enrol = load_dataset(paths['output_dirs']['enrolment'], 'enrolment')
    df_enrol = clean_column_names(df_enrol)
    enrol_metrics = get_metrics(df_enrol)
    print(f"Enrolment Metrics: {enrol_metrics}")
    df_enrol_agg = preprocess_packet(df_enrol, enrol_metrics)
    
    # Demographic
    df_demo = load_dataset(paths['output_dirs']['demographic'], 'demographic')
    df_demo = clean_column_names(df_demo)
    demo_metrics = get_metrics(df_demo)
    print(f"Demographic Metrics: {demo_metrics}")
    df_demo_agg = preprocess_packet(df_demo, demo_metrics)
    
    # Rename demographic columns to add demo_ prefix if not already present
    rename_map = {}
    for col in df_demo_agg.columns:
        if col not in ['date','state','district'] and not col.startswith('demo_'):
            rename_map[col] = f"demo_{col}"
    if rename_map:
        df_demo_agg = df_demo_agg.rename(columns=rename_map)
    
    # Biometric
    df_bio = load_dataset(paths['output_dirs']['biometric'], 'biometric')
    df_bio = clean_column_names(df_bio)
    bio_metrics = get_metrics(df_bio)
    print(f"Biometric Metrics: {bio_metrics}")
    df_bio_agg = preprocess_packet(df_bio, bio_metrics)
    
    # Rename biometric columns to add bio_ prefix if not already present
    rename_map_bio = {}
    for col in df_bio_agg.columns:
         if col not in ['date','state','district'] and not col.startswith('bio_'):
            rename_map_bio[col] = f"bio_{col}"
    if rename_map_bio:
        df_bio_agg = df_bio_agg.rename(columns=rename_map_bio)
    
    # Merge
    print("\n--- MERGING DATASETS ---")
    merged_df = pd.merge(df_enrol_agg, df_demo_agg, on=['date', 'state', 'district'], how='outer')
    merged_df = pd.merge(merged_df, df_bio_agg, on=['date', 'state', 'district'], how='outer')
    merged_df = merged_df.fillna(0)
    print(f"Data Shape: {merged_df.shape}")
    
    # 2. FEATURE ENGINEERING
    print("\n--- FEATURE ENGINEERING ---")
    merged_df = create_features(merged_df)
    
    # 3. ANALYSIS
    print("\n--- ANALYSIS (Z-SCORES) ---")
    merged_df = run_analysis(merged_df)
    print(merged_df[['district', 'service_stress_ratio', 'stress_category']].sample(5))
    
    # Save processed data
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    out_csv = os.path.join(repo_root, 'data', 'processed', 'analytical_dataset.csv')
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    merged_df.to_csv(out_csv, index=False)
    print(f"Analytical dataset saved to {out_csv}")
    
    # Compute and save district-level statistics
    district_stats = compute_district_statistics(merged_df)
    stats_csv = os.path.join(repo_root, 'outputs', 'tables', 'district_stress_statistics.csv')
    os.makedirs(os.path.dirname(stats_csv), exist_ok=True)
    district_stats.to_csv(stats_csv, index=False)
    print(f"District statistics saved to {stats_csv}")
    print(f"\nTop 10 Stressed Districts:")
    print(district_stats[['state', 'district', 'district_stress_ratio', 'stress_category']].head(10).to_string(index=False))
    
    # 4. MODELING
    print("\n--- TRAINING MODEL ---")
    model, X_test, y_test = train_stress_model(merged_df)
    evaluate_model(model, X_test, y_test)
    save_model(model, os.path.join(repo_root, 'outputs', 'models'))
    
    # 5. VISUALIZATION
    print("\n--- GENERATING VISUALS ---")
    set_style()
    fig_dir = os.path.join(repo_root, 'outputs', 'figures')
    plot_stress_distribution(merged_df, fig_dir)
    plot_top_districts(merged_df, fig_dir)
    plot_time_series(merged_df, fig_dir)
    plot_feature_importance(model, fig_dir)
    print("Visuals saved.")
    
    # 6. ENHANCEMENT ANALYSES
    output_base = repo_root
    
    # 6.1 Stress Driver Analysis
    run_stress_driver_analysis(merged_df, output_base)
    
    # 6.2 Stress Stability & Persistence Analysis
    run_stress_stability_analysis(merged_df, output_base)
    
    # 6.3 Temporal Trend Analysis
    run_temporal_trend_analysis(merged_df, output_base)
    
    # 6.4 Policy Action Mapping
    from src.stress_stability import compute_stress_persistence
    from src.temporal_trends import compute_stress_trend_change
    
    persistence_df = compute_stress_persistence(merged_df)
    trend_df = compute_stress_trend_change(merged_df)
    
    run_policy_mapping_analysis(
        stress_stats_df=district_stats,
        persistence_df=persistence_df,
        trend_df=trend_df,
        output_dir=output_base
    )
    
    # 7. ADVANCED INSIGHTS (Winning-Level Analysis)
    print("\n--- GENERATING ADVANCED INSIGHTS ---")
    insights_dict = run_advanced_insights(
        merged_df,
        district_stats,
        persistence_df=persistence_df,
        trend_df=trend_df,
        output_dir=output_base
    )
    
    # Generate advanced visualizations
    generate_all_advanced_visualizations(insights_dict, output_base, merged_df=merged_df)
    
    # 8. ENHANCED INSIGHTS (Competition-Winning Analysis)
    print("\n--- GENERATING ENHANCED INSIGHTS ---")
    enhanced_insights = run_enhanced_insights(merged_df, output_dir=output_base)
    
    # Generate enhanced visualizations
    generate_all_enhanced_visualizations(enhanced_insights, output_base)
    
    print("\n--- PIPELINE COMPLETE ---")
    print("\nAll analyses completed successfully!")
    print("Check outputs/tables/ and outputs/figures/ for all analysis results.")

if __name__ == "__main__":
    main()
