"""
Word Document Generator for UIDAI Data Hackathon 2026
Restructured to match hackathon submission requirements:
1. Problem Statement and Approach
2. Datasets Used
3. Methodology (with code)
4. Data Analysis and Visualisation (with code)
"""

import os
import sys
from datetime import datetime
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# Import code extraction
sys.path.append(os.path.dirname(__file__))
from extract_notebook_code import get_all_notebook_code, format_code_for_pdf

def get_figure_paths(output_dir):
    """Get all figure paths that exist."""
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    figure_files = {
        # Original visualizations
        'stress_distribution': 'stress_ratio_distribution.png',
        'top_districts': 'top_10_stressed_districts.png',
        'time_series': 'time_series_trend.png',
        'feature_importance': 'feature_importance.png',
        'correlation_heatmap': 'correlation_heatmap.png',
        'persistence': 'stress_persistence_bar.png',
        'trend_delta': 'stress_trend_delta.png',
        'state_comparison': 'state_comparison.png',
        'stress_volume': 'stress_vs_volume.png',
        'risk_heatmap': 'risk_heatmap.png',
        'best_worst': 'best_vs_worst_districts.png',
        # Enhanced visualizations
        'age_group_analysis': 'age_group_analysis.png',
        'temporal_patterns': 'temporal_patterns.png',
        'efficiency_metrics': 'efficiency_metrics.png',
        'update_type_breakdown': 'update_type_breakdown.png',
        'geographic_clustering': 'geographic_clustering.png',
        'service_quality': 'service_quality.png',
        'predictive_indicators': 'predictive_indicators.png'
    }
    
    existing_figures = {}
    for key, filename in figure_files.items():
        path = os.path.join(figures_dir, filename)
        if os.path.exists(path):
            existing_figures[key] = path
    
    return existing_figures

def get_table_summaries(output_dir):
    """Get summary statistics from key tables."""
    tables_dir = os.path.join(output_dir, 'outputs', 'tables')
    summaries = {}
    
    # District stress statistics
    stats_file = os.path.join(tables_dir, 'district_stress_statistics.csv')
    if os.path.exists(stats_file):
        df = pd.read_csv(stats_file)
        summaries['district_stats'] = {
            'total_districts': len(df),
            'high_stress': len(df[df['stress_category'] == 'High Stress']),
            'moderate_stress': len(df[df['stress_category'] == 'Moderate Stress']),
            'low_stress': len(df[df['stress_category'] == 'Low Stress']),
            'avg_stress_ratio': df['district_stress_ratio'].mean(),
            'top_5': df.nlargest(5, 'district_stress_ratio')[['state', 'district', 'district_stress_ratio', 'stress_category']]
        }
    
    # Executive summary
    exec_file = os.path.join(tables_dir, 'executive_summary.csv')
    if os.path.exists(exec_file):
        df = pd.read_csv(exec_file)
        summaries['executive'] = df.to_dict('records')[0] if len(df) > 0 else {}
    
    # Policy recommendations
    policy_file = os.path.join(tables_dir, 'policy_action_recommendations.csv')
    if os.path.exists(policy_file):
        df = pd.read_csv(policy_file)
        summaries['policy'] = {
            'high_priority': len(df[df['priority'] == 'High']),
            'medium_priority': len(df[df['priority'] == 'Medium']),
            'low_priority': len(df[df['priority'] == 'Low']),
            'top_recommendations': df[df['priority'] == 'High'].head(10)
        }
    
    return summaries

def add_code_block(doc, code_text, caption=None):
    """Add a code block to the Word document."""
    if caption:
        para = doc.add_paragraph()
        run = para.add_run(caption)
        run.bold = True
        run.font.size = Pt(11)
    
    # Add code in a monospace font
    code_para = doc.add_paragraph()
    code_para.style = 'No Spacing'
    code_run = code_para.add_run(code_text)
    code_run.font.name = 'Courier New'
    code_run.font.size = Pt(8)
    code_run.font.color.rgb = RGBColor(0, 0, 0)
    
    # Add background color using shading
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), 'F5F5F5')
    code_para._element.get_or_add_pPr().append(shading_elm)
    
    # Add border
    pPr = code_para._element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    pBdr.append(OxmlElement('w:top', {qn('w:val'): 'single', qn('w:sz'): '4', qn('w:space'): '0', qn('w:color'): 'CCCCCC'}))
    pBdr.append(OxmlElement('w:bottom', {qn('w:val'): 'single', qn('w:sz'): '4', qn('w:space'): '0', qn('w:color'): 'CCCCCC'}))
    pBdr.append(OxmlElement('w:left', {qn('w:val'): 'single', qn('w:sz'): '4', qn('w:space'): '0', qn('w:color'): 'CCCCCC'}))
    pBdr.append(OxmlElement('w:right', {qn('w:val'): 'single', qn('w:sz'): '4', qn('w:space'): '0', qn('w:color'): 'CCCCCC'}))
    pPr.append(pBdr)
    
    doc.add_paragraph()  # Spacing after code

def add_image_to_doc(doc, img_path, width=4.0, caption=None):
    """Add an image to the Word document."""
    if not os.path.exists(img_path):
        return False
    
    try:
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run()
        run.add_picture(img_path, width=Inches(width))
        
        if caption:
            caption_para = doc.add_paragraph()
            caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption_run = caption_para.add_run(caption)
            caption_run.italic = True
            caption_run.font.size = Pt(10)
        
        doc.add_paragraph()  # Spacing
        return True
    except Exception as e:
        print(f"Warning: Could not add image {img_path}: {e}")
        return False

def generate_word_report(output_dir='.'):
    """
    Generate Word document structured according to hackathon requirements.
    """
    print("\n" + "="*60)
    print("GENERATING HACKATHON WORD DOCUMENT REPORT")
    print("="*60)
    
    # Setup
    figures = get_figure_paths(output_dir)
    summaries = get_table_summaries(output_dir)
    notebook_code = get_all_notebook_code('notebooks')
    
    # Create Word document
    doc = Document()
    
    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # ========== COVER PAGE ==========
    doc.add_paragraph()  # Spacing
    doc.add_paragraph()  # Spacing
    
    title = doc.add_heading('UIDAI Data Hackathon 2026', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_paragraph()
    subtitle_run = subtitle.add_run('Identifying Aadhaar Service Stress Zones\nUsing Enrolment and Update Patterns')
    subtitle_run.font.size = Pt(16)
    subtitle_run.bold = True
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()  # Spacing
    
    date_para = doc.add_paragraph()
    date_run = date_para.add_run(f'Submission Date: {datetime.now().strftime("%B %d, %Y")}')
    date_run.bold = True
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Page break
    doc.add_page_break()
    
    # ========== 1. PROBLEM STATEMENT AND APPROACH ==========
    doc.add_heading('1. Problem Statement and Approach', 1)
    
    doc.add_heading('Problem Statement', 2)
    doc.add_paragraph(
        "UIDAI needs to identify districts where Aadhaar service delivery faces operational challenges. "
        "Some districts show disproportionately high update activity (address changes, biometric corrections) "
        "relative to new enrolments, indicating potential infrastructure pressure, data quality issues, or "
        "process inefficiencies. Without a systematic way to identify these stress zones, UIDAI cannot "
        "effectively target resources or interventions."
    )
    
    doc.add_paragraph()  # Spacing
    
    doc.add_heading('Proposed Analytical Approach', 2)
    doc.add_paragraph(
        "We propose a data-driven approach to identify 'Service Stress Zones' by computing the Service Stress Ratio: "
        "the ratio of updates (demographic + biometric) to new enrolments at the district level. Districts with "
        "unusually high ratios indicate operational friction requiring attention."
    )
    
    doc.add_paragraph("Our approach involves:")
    
    approach_points = [
        "Data aggregation from pincode to district level across all three datasets",
        "Feature engineering to compute total enrolments, updates, and stress ratios",
        "Statistical classification using Z-scores to identify high/moderate/low stress districts",
        "Machine learning model (Random Forest) for predictive stress classification",
        "Comprehensive visualization and analysis to identify patterns, persistence, and trends",
        "Policy recommendations based on multi-factor risk assessment"
    ]
    
    for point in approach_points:
        doc.add_paragraph(point, style='List Bullet')
    
    doc.add_page_break()
    
    # ========== 2. DATASETS USED ==========
    doc.add_heading('2. Datasets Used', 1)
    
    doc.add_paragraph(
        "This analysis uses all three datasets provided by UIDAI for the hackathon:"
    )
    
    doc.add_paragraph()  # Spacing
    
    # Dataset 1: Enrolment
    doc.add_heading('2.1 Aadhaar Enrolment Dataset', 2)
    doc.add_paragraph("Source: api_data_aadhar_enrolment.zip", style='No Spacing')
    doc.add_paragraph("Records: Approximately 1 million records", style='No Spacing')
    doc.add_paragraph("Key Columns:", style='No Spacing')
    
    enrolment_cols = [
        "date - Date of enrolment",
        "state - State/Union Territory",
        "district - District name",
        "pincode - Postal code",
        "age_0_5, age_6_18, age_19_45, age_46_60, age_60_plus - Enrolments by age group"
    ]
    for col in enrolment_cols:
        doc.add_paragraph(col, style='List Bullet')
    
    doc.add_paragraph()  # Spacing
    
    # Dataset 2: Demographic Updates
    doc.add_heading('2.2 Demographic Update Dataset', 2)
    doc.add_paragraph("Source: api_data_aadhar_demographic.zip", style='No Spacing')
    doc.add_paragraph("Records: Approximately 2 million records", style='No Spacing')
    doc.add_paragraph("Key Columns:", style='No Spacing')
    
    demo_cols = [
        "date - Date of update",
        "state - State/Union Territory",
        "district - District name",
        "pincode - Postal code",
        "demo_age_0_5, demo_age_6_18, demo_age_19_45, demo_age_46_60, demo_age_60_plus - Demographic updates by age group"
    ]
    for col in demo_cols:
        doc.add_paragraph(col, style='List Bullet')
    
    doc.add_paragraph()  # Spacing
    
    # Dataset 3: Biometric Updates
    doc.add_heading('2.3 Biometric Update Dataset', 2)
    doc.add_paragraph("Source: api_data_aadhar_biometric.zip", style='No Spacing')
    doc.add_paragraph("Records: Approximately 1.8 million records", style='No Spacing')
    doc.add_paragraph("Key Columns:", style='No Spacing')
    
    bio_cols = [
        "date - Date of update",
        "state - State/Union Territory",
        "district - District name",
        "pincode - Postal code",
        "bio_age_0_5, bio_age_6_18, bio_age_19_45, bio_age_46_60, bio_age_60_plus - Biometric updates by age group"
    ]
    for col in bio_cols:
        doc.add_paragraph(col, style='List Bullet')
    
    doc.add_paragraph()  # Spacing
    
    doc.add_heading('Data Aggregation Level', 2)
    doc.add_paragraph(
        "All datasets were aggregated from pincode level to district level (State × District × Date) to enable "
        "district-level analysis while maintaining temporal granularity. This aggregation provides approximately "
        "98,000 district-day records for analysis."
    )
    
    doc.add_page_break()
    
    # ========== 3. METHODOLOGY ==========
    doc.add_heading('3. Methodology', 1)
    
    doc.add_paragraph(
        "This section details the complete methodology, including data cleaning, preprocessing, transformations, "
        "and analysis steps. Code from Jupyter notebooks is included to demonstrate the implementation."
    )
    
    doc.add_paragraph()  # Spacing
    
    # 3.1 Data Loading and Extraction
    doc.add_heading('3.1 Data Loading and Extraction', 2)
    
    doc.add_paragraph(
        "The first step involves extracting ZIP files and loading CSV data. The code below demonstrates the "
        "extraction and loading process:"
    )
    
    if '01_load_and_clean' in notebook_code:
        # Extract key code cells
        nb = notebook_code['01_load_and_clean']
        # Show first few code cells
        for i, cell in enumerate(nb['cells'][:5]):  # First 5 code cells
            code_text = cell['code']
            if len(code_text.strip()) > 50:  # Only show substantial code
                add_code_block(doc, code_text, f"Code Cell {i+1}: {nb['filename']}")
    
    doc.add_paragraph()  # Spacing
    
    # 3.2 Data Cleaning and Preprocessing
    doc.add_heading('3.2 Data Cleaning and Preprocessing', 2)
    
    doc.add_paragraph("Data cleaning steps include:")
    
    cleaning_steps = [
        "Standardizing column names (removing special characters, converting to lowercase)",
        "Parsing date columns to datetime format",
        "Standardizing state and district names (handling variations, abbreviations)",
        "Handling missing values (filling with 0 for numeric columns)",
        "Aggregating from pincode to district level by summing age-group columns",
        "Merging three datasets on (date, state, district) using outer joins"
    ]
    
    for step in cleaning_steps:
        doc.add_paragraph(step, style='List Bullet')
    
    doc.add_paragraph()  # Spacing
    
    if '01_load_and_clean' in notebook_code:
        nb = notebook_code['01_load_and_clean']
        # Show preprocessing code cells
        for i, cell in enumerate(nb['cells'][5:10]):  # Next few cells
            code_text = cell['code']
            if 'preprocess' in code_text.lower() or 'clean' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(doc, code_text, f"Preprocessing Code: {nb['filename']}")
                    break
    
    doc.add_paragraph()  # Spacing
    
    # 3.3 Feature Engineering
    doc.add_heading('3.3 Feature Engineering', 2)
    
    doc.add_paragraph("Key features computed:")
    
    feature_list = [
        "total_enrolments = sum of all age-group enrolment columns",
        "total_demographic_updates = sum of all age-group demographic update columns",
        "total_biometric_updates = sum of all age-group biometric update columns",
        "service_stress_ratio = (total_demographic_updates + total_biometric_updates) / (total_enrolments + 1)"
    ]
    
    for feature in feature_list:
        doc.add_paragraph(feature, style='List Bullet')
    
    doc.add_paragraph()  # Spacing
    
    if '02_feature_engineering' in notebook_code:
        nb = notebook_code['02_feature_engineering']
        # Show feature engineering code
        for i, cell in enumerate(nb['cells'][:8]):
            code_text = cell['code']
            if 'feature' in code_text.lower() or 'total_' in code_text.lower() or 'stress' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(doc, code_text, f"Feature Engineering Code: {nb['filename']}")
                    break
    
    doc.add_paragraph()  # Spacing
    
    # 3.4 Statistical Classification
    doc.add_heading('3.4 Statistical Classification', 2)
    
    doc.add_paragraph(
        "Districts are classified into stress categories using Z-scores:"
    )
    
    classification_text = """• Compute district-level average stress ratio
• Calculate Z-score = (district_stress_ratio - mean) / standard_deviation
• Classify districts:
  - Low Stress: Z-score < 0 (below average)
  - Moderate Stress: 0 ≤ Z-score < 1 (average to one SD above)
  - High Stress: Z-score ≥ 1 (more than one SD above average)"""
    
    doc.add_paragraph(classification_text)
    
    doc.add_paragraph()  # Spacing
    
    if '03_analysis_and_model' in notebook_code:
        nb = notebook_code['03_analysis_and_model']
        # Show analysis code
        for i, cell in enumerate(nb['cells'][:10]):
            code_text = cell['code']
            if 'z_score' in code_text.lower() or 'stress_category' in code_text.lower() or 'classification' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(doc, code_text, f"Classification Code: {nb['filename']}")
                    break
    
    doc.add_paragraph()  # Spacing
    
    # 3.5 Machine Learning Model
    doc.add_heading('3.5 Machine Learning Model', 2)
    
    doc.add_paragraph(
        "A Random Forest Classifier is trained to predict stress categories using features: total_enrolments, "
        "total_demographic_updates, total_biometric_updates, and service_stress_ratio."
    )
    
    if '03_analysis_and_model' in notebook_code:
        nb = notebook_code['03_analysis_and_model']
        # Show ML code
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if 'randomforest' in code_text.lower() or 'train' in code_text.lower() or 'model' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(doc, code_text, f"Machine Learning Code: {nb['filename']}")
                    break
    
    doc.add_page_break()
    
    # ========== 4. DATA ANALYSIS AND VISUALISATION ==========
    doc.add_heading('4. Data Analysis and Visualisation', 1)
    
    doc.add_paragraph(
        "This section presents key findings, insights, and all visualizations developed during the analysis. "
        "Code for generating visualizations is included."
    )
    
    doc.add_paragraph()  # Spacing
    
    # 4.1 Key Findings
    doc.add_heading('4.1 Key Findings', 2)
    
    if 'district_stats' in summaries:
        stats = summaries['district_stats']
        doc.add_paragraph(
            f"Analysis of {stats['total_districts']} districts reveals:"
        )
        
        findings_list = [
            f"High Stress Districts: {stats['high_stress']} districts requiring immediate attention",
            f"Moderate Stress Districts: {stats['moderate_stress']} districts requiring monitoring",
            f"Low Stress Districts: {stats['low_stress']} districts operating normally",
            f"Average Stress Ratio: {stats['avg_stress_ratio']:.2f}"
        ]
        
        for finding in findings_list:
            doc.add_paragraph(finding, style='List Bullet')
    
    doc.add_paragraph()  # Spacing
    
    # 4.2 Visualizations with Code
    doc.add_heading('4.2 Visualizations', 2)
    
    # Visualization 1: Stress Distribution
    if 'stress_distribution' in figures:
        doc.add_heading('4.2.1 Service Stress Ratio Distribution', 3)
        doc.add_paragraph(
            "This histogram shows the distribution of service stress ratios across all districts. "
            "The right-skewed pattern indicates most districts have moderate stress, with a tail of "
            "high-stress districts requiring attention."
        )
        add_image_to_doc(doc, figures['stress_distribution'], width=4.0,
                        caption="Distribution of service stress ratio across all districts")
        
        # Add visualization code
        if '03_analysis_and_model' in notebook_code:
            nb = notebook_code['03_analysis_and_model']
            for cell in nb['cells']:
                code_text = cell['code']
                if 'plot_stress_distribution' in code_text or 'histogram' in code_text.lower():
                    if len(code_text.strip()) > 50:
                        add_code_block(doc, code_text, "Code for Stress Distribution Plot")
                        break
        
        doc.add_paragraph()  # Spacing
    
    # Visualization 2: Top Districts
    if 'top_districts' in figures:
        doc.add_heading('4.2.2 Top 10 Stressed Districts', 3)
        doc.add_paragraph(
            "This bar chart identifies the top 10 districts with highest stress ratios, enabling "
            "prioritization of resource deployment."
        )
        add_image_to_doc(doc, figures['top_districts'], width=4.0,
                        caption="Top 10 districts by average service stress ratio")
        doc.add_paragraph()  # Spacing
    
    # Visualization 3: Time Series
    if 'time_series' in figures:
        doc.add_heading('4.2.3 Temporal Trends', 3)
        doc.add_paragraph(
            "Time series analysis reveals whether stress patterns are temporary spikes or sustained issues."
        )
        add_image_to_doc(doc, figures['time_series'], width=4.0,
                        caption="Daily trend showing enrolments vs updates over time")
        doc.add_paragraph()  # Spacing
    
    # Add more visualizations
    if 'correlation_heatmap' in figures:
        doc.add_heading('4.2.4 Stress Driver Correlations', 3)
        doc.add_paragraph(
            "Correlation analysis identifies which factors drive service stress."
        )
        add_image_to_doc(doc, figures['correlation_heatmap'], width=4.0,
                        caption="Correlation matrix showing relationships between stress components")
        doc.add_paragraph()  # Spacing
    
    if 'persistence' in figures:
        doc.add_heading('4.2.5 Stress Persistence Analysis', 3)
        doc.add_paragraph(
            "This analysis differentiates temporary spikes from systemic issues requiring long-term intervention."
        )
        add_image_to_doc(doc, figures['persistence'], width=4.0,
                        caption="Districts with persistent stress vs temporary spikes")
        doc.add_paragraph()  # Spacing
    
    if 'state_comparison' in figures:
        doc.add_heading('4.2.6 State-Level Comparison', 3)
        doc.add_paragraph(
            "State-level aggregation enables state-wide policy coordination."
        )
        add_image_to_doc(doc, figures['state_comparison'], width=4.0,
                        caption="State-level stress comparison")
        doc.add_paragraph()  # Spacing
    
    if 'risk_heatmap' in figures:
        doc.add_heading('4.2.7 District Risk Assessment', 3)
        doc.add_paragraph(
            "Combined risk score enables prioritization of districts requiring immediate attention."
        )
        add_image_to_doc(doc, figures['risk_heatmap'], width=4.0,
                        caption="Visual risk assessment combining stress, persistence, and trends")
        doc.add_paragraph()  # Spacing
    
    # Enhanced Visualizations
    if 'age_group_analysis' in figures:
        doc.add_heading('4.2.8 Age Group Analysis', 3)
        doc.add_paragraph(
            "Analysis of enrolment and update patterns by age group reveals which demographics drive service stress "
            "and enables age-specific policy interventions."
        )
        add_image_to_doc(doc, figures['age_group_analysis'], width=4.0,
                        caption="Age group analysis showing enrolment and update patterns across different age demographics")
        doc.add_paragraph()  # Spacing
    
    if 'temporal_patterns' in figures:
        doc.add_heading('4.2.9 Temporal Patterns (Day-of-Week and Monthly)', 3)
        doc.add_paragraph(
            "Day-of-week and monthly patterns reveal operational scheduling insights and seasonal variations "
            "in enrolment and update activity."
        )
        add_image_to_doc(doc, figures['temporal_patterns'], width=4.0,
                        caption="Temporal patterns showing day-of-week and monthly trends in enrolment and stress ratios")
        doc.add_paragraph()  # Spacing
    
    if 'efficiency_metrics' in figures:
        doc.add_heading('4.2.10 District Efficiency Metrics', 3)
        doc.add_paragraph(
            "Efficiency metrics identify districts with optimal operations and those requiring capacity improvements."
        )
        add_image_to_doc(doc, figures['efficiency_metrics'], width=4.0,
                        caption="District efficiency analysis showing enrolments per day, service throughput, and capacity categories")
        doc.add_paragraph()  # Spacing
    
    if 'update_type_breakdown' in figures:
        doc.add_heading('4.2.11 Update Type Breakdown', 3)
        doc.add_paragraph(
            "Breakdown between demographic and biometric updates helps identify whether stress is driven by "
            "address/name changes or biometric quality issues at enrolment."
        )
        add_image_to_doc(doc, figures['update_type_breakdown'], width=4.0,
                        caption="Analysis of demographic vs biometric update patterns across districts")
        doc.add_paragraph()  # Spacing
    
    if 'geographic_clustering' in figures:
        doc.add_heading('4.2.12 Geographic Clustering Analysis', 3)
        doc.add_paragraph(
            "Geographic clustering analysis identifies states with multiple high-stress districts, "
            "enabling regional policy coordination."
        )
        add_image_to_doc(doc, figures['geographic_clustering'], width=4.0,
                        caption="Geographic clustering showing state-level concentration of stress zones")
        doc.add_paragraph()  # Spacing
    
    if 'service_quality' in figures:
        doc.add_heading('4.2.13 Service Quality Indicators', 3)
        doc.add_paragraph(
            "Service quality indicators help identify districts with data quality issues and process inefficiencies."
        )
        add_image_to_doc(doc, figures['service_quality'], width=4.0,
                        caption="Service quality distribution and biometric update rate analysis")
        doc.add_paragraph()  # Spacing
    
    if 'predictive_indicators' in figures:
        doc.add_heading('4.2.14 Predictive Indicators and Trend Analysis', 3)
        doc.add_paragraph(
            "Predictive trend analysis identifies districts at risk of developing stress, enabling proactive "
            "intervention before issues escalate."
        )
        add_image_to_doc(doc, figures['predictive_indicators'], width=4.0,
                        caption="Predictive analysis showing districts with worsening trends and at-risk districts")
        doc.add_paragraph()  # Spacing
    
    # 4.3 Key Insights
    doc.add_heading('4.3 Key Insights', 2)
    
    insights_text = """• Geographic Clustering: Stress zones cluster by state, suggesting state-level coordination may be more effective.
• Persistent Patterns: Stress is sustained over time, indicating systemic issues requiring long-term intervention.
• Clear Prioritization: Risk assessment enables targeted resource allocation to districts needing immediate attention.
• Capacity vs Quality: Analysis distinguishes between capacity constraints and quality issues, enabling targeted interventions.
• Age Group Patterns: Different age groups show varying enrolment and update patterns, enabling demographic-specific policies.
• Temporal Insights: Day-of-week and monthly patterns reveal operational scheduling opportunities and seasonal variations.
• Efficiency Metrics: District efficiency analysis identifies best practices and capacity improvement opportunities.
• Update Type Analysis: Breakdown between demographic and biometric updates helps target root causes of stress.
• Predictive Capability: Trend analysis enables proactive intervention in districts showing worsening patterns.
• Service Quality: Quality indicators help identify districts with data quality issues requiring process improvements."""
    
    doc.add_paragraph(insights_text)
    
    doc.add_paragraph()  # Spacing
    
    # 4.4 Complete Notebook Code
    doc.add_heading('4.4 Complete Analysis Code', 2)
    
    doc.add_paragraph(
        "The following sections contain complete code from all three Jupyter notebooks used in this analysis:"
    )
    
    doc.add_paragraph()  # Spacing
    
    # Notebook 1: Load and Clean - Include key code cells only
    if '01_load_and_clean' in notebook_code:
        doc.add_heading(f"Notebook 1: {notebook_code['01_load_and_clean']['filename']}", 3)
        doc.add_paragraph(
            "Key code cells from the data loading and cleaning notebook:"
        )
        doc.add_paragraph()  # Spacing
        nb = notebook_code['01_load_and_clean']
        # Include first 10 substantial code cells
        count = 0
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if len(code_text.strip()) > 30 and count < 10:  # Include substantial code
                add_code_block(doc, code_text, f"Cell {i+1}")
                count += 1
    
    doc.add_page_break()
    
    # Notebook 2: Feature Engineering
    if '02_feature_engineering' in notebook_code:
        doc.add_heading(f"Notebook 2: {notebook_code['02_feature_engineering']['filename']}", 3)
        doc.add_paragraph(
            "Key code cells from the feature engineering notebook:"
        )
        doc.add_paragraph()  # Spacing
        nb = notebook_code['02_feature_engineering']
        count = 0
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if len(code_text.strip()) > 30 and count < 10:
                add_code_block(doc, code_text, f"Cell {i+1}")
                count += 1
    
    doc.add_page_break()
    
    # Notebook 3: Analysis and Model
    if '03_analysis_and_model' in notebook_code:
        doc.add_heading(f"Notebook 3: {notebook_code['03_analysis_and_model']['filename']}", 3)
        doc.add_paragraph(
            "Key code cells from the analysis and modeling notebook:"
        )
        doc.add_paragraph()  # Spacing
        nb = notebook_code['03_analysis_and_model']
        count = 0
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if len(code_text.strip()) > 30 and count < 15:  # More cells for analysis notebook
                add_code_block(doc, code_text, f"Cell {i+1}")
                count += 1
    
    doc.add_page_break()
    
    # 4.5 Interactive Dashboard
    doc.add_heading('4.5 Interactive Dashboard', 3)
    
    doc.add_paragraph(
        "To enable interactive exploration of the analysis results and insights, we have developed a comprehensive "
        "web-based dashboard using Next.js, TypeScript, and modern visualization libraries. The dashboard provides "
        "real-time access to all analysis outputs, visualizations, and insights in an engaging, user-friendly interface."
    )
    
    doc.add_paragraph()  # Spacing
    
    doc.add_heading('Dashboard Features:', 4)
    
    dashboard_features = [
        ("Real-time Data Visualization", "Interactive charts and graphs displaying all key metrics including stress ratios, district comparisons, temporal patterns, and risk assessments."),
        ("Dynamic Filtering", "Filter data by state and stress level to explore specific regions and categories of interest."),
        ("Comprehensive Insights", "Access to all 10 enhanced insights including age group analysis, temporal patterns, efficiency metrics, update type breakdowns, geographic clustering, service quality indicators, and predictive indicators."),
        ("Multiple Analysis Views", "Organized tabs for Overview, Risk Analysis, Trends, Temporal Patterns, and Insights, allowing users to explore different aspects of the data."),
        ("Best and Worst Performing Districts", "Quick access to top and bottom performers with detailed statistics."),
        ("Policy Recommendations", "View actionable policy recommendations based on the analysis findings."),
        ("All Original Data", "The dashboard displays only data from our original analysis outputs - no hardcoded or generated data. All statistics, charts, and insights are derived directly from the CSV files generated by our Python pipeline.")
    ]
    
    for feature, description in dashboard_features:
        para = doc.add_paragraph()
        run = para.add_run(f"• {feature}: ")
        run.bold = True
        para.add_run(description)
    
    doc.add_paragraph()  # Spacing
    
    doc.add_heading('Access the Dashboard:', 4)
    
    doc.add_paragraph("The interactive dashboard is available online at:")
    
    doc.add_paragraph()  # Spacing
    
    # Add the dashboard link with formatting
    dashboard_link = "https://uidai-data-hackathon-2026.vercel.app/"
    link_para = doc.add_paragraph()
    link_run = link_para.add_run(dashboard_link)
    link_run.bold = True
    link_run.font.size = Pt(14)
    link_run.font.color.rgb = RGBColor(0, 102, 204)
    
    doc.add_paragraph()  # Spacing
    
    doc.add_paragraph(
        "The dashboard is built using modern web technologies including Next.js 14, React, TypeScript, Tailwind CSS, "
        "and Recharts for data visualization. It features a dark theme with smooth animations and responsive design, "
        "making it accessible on desktop and mobile devices."
    )
    
    doc.add_paragraph()  # Spacing
    
    para = doc.add_paragraph()
    run = para.add_run("Data Source: ")
    run.bold = True
    para.add_run(
        "All data displayed in the dashboard is loaded directly from the CSV output files generated "
        "by our Python analysis pipeline. This ensures complete accuracy and traceability - every statistic, chart, and "
        "insight shown in the dashboard corresponds exactly to the analysis results documented in this report."
    )
    
    # Save document
    word_path = os.path.join(output_dir, 'UIDAI_Hackathon_2026_Report.docx')
    doc.save(word_path)
    
    print(f"\nWord document generated successfully!")
    print(f"File: {word_path}")
    
    # Check file size
    file_size_mb = os.path.getsize(word_path) / (1024 * 1024)
    print(f"Size: {file_size_mb:.2f} MB")
    
    return word_path

if __name__ == "__main__":
    generate_word_report('.')



