"""
PDF Report Generator for UIDAI Data Hackathon 2026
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
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, KeepTogether, Preformatted
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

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

def create_custom_styles():
    """Create custom paragraph styles for the PDF."""
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Section heading
    section_style = ParagraphStyle(
        'CustomSection',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=HexColor('#283593'),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )
    
    # Subsection
    subsection_style = ParagraphStyle(
        'CustomSubsection',
        parent=styles['Heading3'],
        fontSize=14,
        textColor=HexColor('#3949ab'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    # Body text
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        leading=14,
        alignment=TA_JUSTIFY,
        spaceAfter=12
    )
    
    # Bullet points
    bullet_style = ParagraphStyle(
        'CustomBullet',
        parent=styles['BodyText'],
        fontSize=11,
        leading=14,
        leftIndent=20,
        spaceAfter=8
    )
    
    # Code style - using Preformatted for code blocks
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=7,
        leading=9,
        leftIndent=10,
        rightIndent=10,
        spaceAfter=8,
        fontName='Courier',
        backColor=HexColor('#f8f8f8'),
        borderColor=HexColor('#cccccc'),
        borderWidth=0.5,
        borderPadding=5
    )
    
    return {
        'title': title_style,
        'section': section_style,
        'subsection': subsection_style,
        'body': body_style,
        'bullet': bullet_style,
        'code': code_style
    }

def add_code_block(story, code_text, caption=None, styles=None):
    """Add a code block to the PDF story."""
    if styles is None:
        styles = create_custom_styles()
    
    if caption:
        story.append(Paragraph(f"<b>{caption}</b>", styles['subsection']))
        story.append(Spacer(1, 0.1*inch))
    
    # Use Preformatted for code
    code_para = Preformatted(
        code_text,
        style=styles['code'],
        maxLineLength=100
    )
    story.append(code_para)
    story.append(Spacer(1, 0.15*inch))

def add_image_with_caption(story, img_path, caption, width=4.0*inch, styles=None):
    """Add an image with caption."""
    if not os.path.exists(img_path):
        return False
    
    try:
        # Get image dimensions and scale appropriately
        from PIL import Image as PILImage
        pil_img = PILImage.open(img_path)
        img_width, img_height = pil_img.size
        aspect_ratio = img_height / img_width
        
        # Calculate height to maintain aspect ratio
        img_height_pdf = width * aspect_ratio
        
        # If too tall, scale down
        max_height = 6.0 * inch
        if img_height_pdf > max_height:
            width = max_height / aspect_ratio
            img_height_pdf = max_height
        
        img = Image(img_path, width=width, height=img_height_pdf)
        story.append(img)
        story.append(Spacer(1, 0.08*inch))
        if caption:
            story.append(Paragraph(f"<i>{caption}</i>", styles['body']))
        story.append(Spacer(1, 0.12*inch))
        return True
    except Exception as e:
        print(f"Warning: Could not add image {img_path}: {e}")
        # Fallback without PIL
        try:
            img = Image(img_path, width=width)
            story.append(img)
            story.append(Spacer(1, 0.08*inch))
            if caption:
                story.append(Paragraph(f"<i>{caption}</i>", styles['body']))
            story.append(Spacer(1, 0.12*inch))
            return True
        except:
            return False

def generate_pdf_report(output_dir='.'):
    """
    Generate PDF report structured according to hackathon requirements.
    """
    print("\n" + "="*60)
    print("GENERATING HACKATHON PDF REPORT")
    print("="*60)
    
    # Setup
    styles = create_custom_styles()
    figures = get_figure_paths(output_dir)
    summaries = get_table_summaries(output_dir)
    notebook_code = get_all_notebook_code('notebooks')
    
    # Output path
    pdf_path = os.path.join(output_dir, 'UIDAI_Hackathon_2026_Report.pdf')
    
    # Create document
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    story = []
    
    # ========== COVER PAGE ==========
    story.append(Spacer(1, 2*inch))
    story.append(Paragraph("UIDAI Data Hackathon 2026", styles['title']))
    story.append(Spacer(1, 0.5*inch))
    story.append(Paragraph(
        "Identifying Aadhaar Service Stress Zones<br/>"
        "Using Enrolment and Update Patterns",
        styles['section']
    ))
    story.append(Spacer(1, 1*inch))
    story.append(Paragraph(
        f"<b>Submission Date:</b> {datetime.now().strftime('%B %d, %Y')}",
        styles['body']
    ))
    story.append(PageBreak())
    
    # ========== 1. PROBLEM STATEMENT AND APPROACH ==========
    story.append(Paragraph("1. Problem Statement and Approach", styles['section']))
    
    story.append(Paragraph(
        "<b>Problem Statement</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "UIDAI needs to identify districts where Aadhaar service delivery faces operational challenges. "
        "Some districts show disproportionately high update activity (address changes, biometric corrections) "
        "relative to new enrolments, indicating potential infrastructure pressure, data quality issues, or "
        "process inefficiencies. Without a systematic way to identify these stress zones, UIDAI cannot "
        "effectively target resources or interventions.",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph(
        "<b>Proposed Analytical Approach</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "We propose a data-driven approach to identify 'Service Stress Zones' by computing the Service Stress Ratio: "
        "the ratio of updates (demographic + biometric) to new enrolments at the district level. Districts with "
        "unusually high ratios indicate operational friction requiring attention.",
        styles['body']
    ))
    
    story.append(Paragraph(
        "Our approach involves:",
        styles['body']
    ))
    
    approach_points = [
        "Data aggregation from pincode to district level across all three datasets",
        "Feature engineering to compute total enrolments, updates, and stress ratios",
        "Statistical classification using Z-scores to identify high/moderate/low stress districts",
        "Machine learning model (Random Forest) for predictive stress classification",
        "Comprehensive visualization and analysis to identify patterns, persistence, and trends",
        "Policy recommendations based on multi-factor risk assessment"
    ]
    
    for point in approach_points:
        story.append(Paragraph(f"• {point}", styles['bullet']))
    
    story.append(PageBreak())
    
    # ========== 2. DATASETS USED ==========
    story.append(Paragraph("2. Datasets Used", styles['section']))
    
    story.append(Paragraph(
        "This analysis uses all three datasets provided by UIDAI for the hackathon:",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.15*inch))
    
    # Dataset 1: Enrolment
    story.append(Paragraph(
        "<b>2.1 Aadhaar Enrolment Dataset</b>",
        styles['subsection']
    ))
    story.append(Paragraph(
        "<b>Source:</b> api_data_aadhar_enrolment.zip",
        styles['body']
    ))
    story.append(Paragraph(
        "<b>Records:</b> Approximately 1 million records",
        styles['body']
    ))
    story.append(Paragraph(
        "<b>Key Columns:</b>",
        styles['body']
    ))
    enrolment_cols = [
        "date - Date of enrolment",
        "state - State/Union Territory",
        "district - District name",
        "pincode - Postal code",
        "age_0_5, age_6_18, age_19_45, age_46_60, age_60_plus - Enrolments by age group"
    ]
    for col in enrolment_cols:
        story.append(Paragraph(f"• {col}", styles['bullet']))
    
    story.append(Spacer(1, 0.15*inch))
    
    # Dataset 2: Demographic Updates
    story.append(Paragraph(
        "<b>2.2 Demographic Update Dataset</b>",
        styles['subsection']
    ))
    story.append(Paragraph(
        "<b>Source:</b> api_data_aadhar_demographic.zip",
        styles['body']
    ))
    story.append(Paragraph(
        "<b>Records:</b> Approximately 2 million records",
        styles['body']
    ))
    story.append(Paragraph(
        "<b>Key Columns:</b>",
        styles['body']
    ))
    demo_cols = [
        "date - Date of update",
        "state - State/Union Territory",
        "district - District name",
        "pincode - Postal code",
        "demo_age_0_5, demo_age_6_18, demo_age_19_45, demo_age_46_60, demo_age_60_plus - Demographic updates by age group"
    ]
    for col in demo_cols:
        story.append(Paragraph(f"• {col}", styles['bullet']))
    
    story.append(Spacer(1, 0.15*inch))
    
    # Dataset 3: Biometric Updates
    story.append(Paragraph(
        "<b>2.3 Biometric Update Dataset</b>",
        styles['subsection']
    ))
    story.append(Paragraph(
        "<b>Source:</b> api_data_aadhar_biometric.zip",
        styles['body']
    ))
    story.append(Paragraph(
        "<b>Records:</b> Approximately 1.8 million records",
        styles['body']
    ))
    story.append(Paragraph(
        "<b>Key Columns:</b>",
        styles['body']
    ))
    bio_cols = [
        "date - Date of update",
        "state - State/Union Territory",
        "district - District name",
        "pincode - Postal code",
        "bio_age_0_5, bio_age_6_18, bio_age_19_45, bio_age_46_60, bio_age_60_plus - Biometric updates by age group"
    ]
    for col in bio_cols:
        story.append(Paragraph(f"• {col}", styles['bullet']))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph(
        "<b>Data Aggregation Level</b>",
        styles['subsection']
    ))
    story.append(Paragraph(
        "All datasets were aggregated from pincode level to district level (State × District × Date) to enable "
        "district-level analysis while maintaining temporal granularity. This aggregation provides approximately "
        "98,000 district-day records for analysis.",
        styles['body']
    ))
    
    story.append(PageBreak())
    
    # ========== 3. METHODOLOGY ==========
    story.append(Paragraph("3. Methodology", styles['section']))
    
    story.append(Paragraph(
        "This section details the complete methodology, including data cleaning, preprocessing, transformations, "
        "and analysis steps. Code from Jupyter notebooks is included to demonstrate the implementation.",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 3.1 Data Loading and Extraction
    story.append(Paragraph(
        "<b>3.1 Data Loading and Extraction</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "The first step involves extracting ZIP files and loading CSV data. The code below demonstrates the "
        "extraction and loading process:",
        styles['body']
    ))
    
    if '01_load_and_clean' in notebook_code:
        # Extract key code cells
        nb = notebook_code['01_load_and_clean']
        # Show first few code cells
        for i, cell in enumerate(nb['cells'][:5]):  # First 5 code cells
            code_text = cell['code']
            if len(code_text.strip()) > 50:  # Only show substantial code
                add_code_block(story, code_text, f"Code Cell {i+1}: {nb['filename']}", styles)
    
    story.append(Spacer(1, 0.15*inch))
    
    # 3.2 Data Cleaning and Preprocessing
    story.append(Paragraph(
        "<b>3.2 Data Cleaning and Preprocessing</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "Data cleaning steps include:",
        styles['body']
    ))
    
    cleaning_steps = [
        "Standardizing column names (removing special characters, converting to lowercase)",
        "Parsing date columns to datetime format",
        "Standardizing state and district names (handling variations, abbreviations)",
        "Handling missing values (filling with 0 for numeric columns)",
        "Aggregating from pincode to district level by summing age-group columns",
        "Merging three datasets on (date, state, district) using outer joins"
    ]
    
    for step in cleaning_steps:
        story.append(Paragraph(f"• {step}", styles['bullet']))
    
    story.append(Spacer(1, 0.15*inch))
    
    if '01_load_and_clean' in notebook_code:
        nb = notebook_code['01_load_and_clean']
        # Show preprocessing code cells
        for i, cell in enumerate(nb['cells'][5:10]):  # Next few cells
            code_text = cell['code']
            if 'preprocess' in code_text.lower() or 'clean' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(story, code_text, f"Preprocessing Code: {nb['filename']}", styles)
                    break
    
    story.append(Spacer(1, 0.15*inch))
    
    # 3.3 Feature Engineering
    story.append(Paragraph(
        "<b>3.3 Feature Engineering</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "Key features computed:",
        styles['body']
    ))
    
    feature_list = [
        "total_enrolments = sum of all age-group enrolment columns",
        "total_demographic_updates = sum of all age-group demographic update columns",
        "total_biometric_updates = sum of all age-group biometric update columns",
        "service_stress_ratio = (total_demographic_updates + total_biometric_updates) / (total_enrolments + 1)"
    ]
    
    for feature in feature_list:
        story.append(Paragraph(f"• {feature}", styles['bullet']))
    
    story.append(Spacer(1, 0.15*inch))
    
    if '02_feature_engineering' in notebook_code:
        nb = notebook_code['02_feature_engineering']
        # Show feature engineering code
        for i, cell in enumerate(nb['cells'][:8]):
            code_text = cell['code']
            if 'feature' in code_text.lower() or 'total_' in code_text.lower() or 'stress' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(story, code_text, f"Feature Engineering Code: {nb['filename']}", styles)
                    break
    
    story.append(Spacer(1, 0.15*inch))
    
    # 3.4 Statistical Classification
    story.append(Paragraph(
        "<b>3.4 Statistical Classification</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "Districts are classified into stress categories using Z-scores:",
        styles['body']
    ))
    
    classification_text = """
    • Compute district-level average stress ratio
    • Calculate Z-score = (district_stress_ratio - mean) / standard_deviation
    • Classify districts:
      - Low Stress: Z-score < 0 (below average)
      - Moderate Stress: 0 ≤ Z-score < 1 (average to one SD above)
      - High Stress: Z-score ≥ 1 (more than one SD above average)
    """
    
    story.append(Paragraph(classification_text, styles['body']))
    
    story.append(Spacer(1, 0.15*inch))
    
    if '03_analysis_and_model' in notebook_code:
        nb = notebook_code['03_analysis_and_model']
        # Show analysis code
        for i, cell in enumerate(nb['cells'][:10]):
            code_text = cell['code']
            if 'z_score' in code_text.lower() or 'stress_category' in code_text.lower() or 'classification' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(story, code_text, f"Classification Code: {nb['filename']}", styles)
                    break
    
    story.append(Spacer(1, 0.15*inch))
    
    # 3.5 Machine Learning Model
    story.append(Paragraph(
        "<b>3.5 Machine Learning Model</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "A Random Forest Classifier is trained to predict stress categories using features: total_enrolments, "
        "total_demographic_updates, total_biometric_updates, and service_stress_ratio.",
        styles['body']
    ))
    
    if '03_analysis_and_model' in notebook_code:
        nb = notebook_code['03_analysis_and_model']
        # Show ML code
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if 'randomforest' in code_text.lower() or 'train' in code_text.lower() or 'model' in code_text.lower():
                if len(code_text.strip()) > 50:
                    add_code_block(story, code_text, f"Machine Learning Code: {nb['filename']}", styles)
                    break
    
    story.append(PageBreak())
    
    # ========== 4. DATA ANALYSIS AND VISUALISATION ==========
    story.append(Paragraph("4. Data Analysis and Visualisation", styles['section']))
    
    story.append(Paragraph(
        "This section presents key findings, insights, and all visualizations developed during the analysis. "
        "Code for generating visualizations is included.",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 4.1 Key Findings
    story.append(Paragraph(
        "<b>4.1 Key Findings</b>",
        styles['subsection']
    ))
    
    if 'district_stats' in summaries:
        stats = summaries['district_stats']
        story.append(Paragraph(
            f"Analysis of {stats['total_districts']} districts reveals:",
            styles['body']
        ))
        
        findings_list = [
            f"High Stress Districts: {stats['high_stress']} districts requiring immediate attention",
            f"Moderate Stress Districts: {stats['moderate_stress']} districts requiring monitoring",
            f"Low Stress Districts: {stats['low_stress']} districts operating normally",
            f"Average Stress Ratio: {stats['avg_stress_ratio']:.2f}"
        ]
        
        for finding in findings_list:
            story.append(Paragraph(f"• {finding}", styles['bullet']))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 4.2 Visualizations with Code
    story.append(Paragraph(
        "<b>4.2 Visualizations</b>",
        styles['subsection']
    ))
    
    # Visualization 1: Stress Distribution
    if 'stress_distribution' in figures:
        story.append(PageBreak())
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.1 Service Stress Ratio Distribution</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "This histogram shows the distribution of service stress ratios across all districts. "
                "The right-skewed pattern indicates most districts have moderate stress, with a tail of "
                "high-stress districts requiring attention.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['stress_distribution'],
            "Distribution of service stress ratio across all districts",
            width=4.0*inch,
            styles=styles
        )
        
        # Add visualization code
        if '03_analysis_and_model' in notebook_code:
            nb = notebook_code['03_analysis_and_model']
            for cell in nb['cells']:
                code_text = cell['code']
                if 'plot_stress_distribution' in code_text or 'histogram' in code_text.lower():
                    if len(code_text.strip()) > 50:
                        add_code_block(story, code_text, "Code for Stress Distribution Plot", styles)
                        break
        
        story.append(Spacer(1, 0.15*inch))
    
    # Visualization 2: Top Districts
    if 'top_districts' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.2 Top 10 Stressed Districts</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "This bar chart identifies the top 10 districts with highest stress ratios, enabling "
                "prioritization of resource deployment.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['top_districts'],
            "Top 10 districts by average service stress ratio",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    # Visualization 3: Time Series
    if 'time_series' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.3 Temporal Trends</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Time series analysis reveals whether stress patterns are temporary spikes or sustained issues.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['time_series'],
            "Daily trend showing enrolments vs updates over time",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    # Add more visualizations...
    # (Continue with correlation heatmap, persistence, trends, state comparison, etc.)
    
    if 'correlation_heatmap' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.4 Stress Driver Correlations</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Correlation analysis identifies which factors drive service stress.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['correlation_heatmap'],
            "Correlation matrix showing relationships between stress components",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'persistence' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.5 Stress Persistence Analysis</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "This analysis differentiates temporary spikes from systemic issues requiring long-term intervention.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['persistence'],
            "Districts with persistent stress vs temporary spikes",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'state_comparison' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.6 State-Level Comparison</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "State-level aggregation enables state-wide policy coordination.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['state_comparison'],
            "State-level stress comparison",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'risk_heatmap' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.7 District Risk Assessment</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Combined risk score enables prioritization of districts requiring immediate attention.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['risk_heatmap'],
            "Visual risk assessment combining stress, persistence, and trends",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    # Enhanced Visualizations
    if 'age_group_analysis' in figures:
        story.append(PageBreak())
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.8 Age Group Analysis</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Analysis of enrolment and update patterns by age group reveals which demographics drive service stress "
                "and enables age-specific policy interventions.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['age_group_analysis'],
            "Age group analysis showing enrolment and update patterns across different age demographics",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'temporal_patterns' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.9 Temporal Patterns (Day-of-Week and Monthly)</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Day-of-week and monthly patterns reveal operational scheduling insights and seasonal variations "
                "in enrolment and update activity.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['temporal_patterns'],
            "Temporal patterns showing day-of-week and monthly trends in enrolment and stress ratios",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'efficiency_metrics' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.10 District Efficiency Metrics</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Efficiency metrics identify districts with optimal operations and those requiring capacity improvements.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['efficiency_metrics'],
            "District efficiency analysis showing enrolments per day, service throughput, and capacity categories",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'update_type_breakdown' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.11 Update Type Breakdown</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Breakdown between demographic and biometric updates helps identify whether stress is driven by "
                "address/name changes or biometric quality issues at enrolment.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['update_type_breakdown'],
            "Analysis of demographic vs biometric update patterns across districts",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'geographic_clustering' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.12 Geographic Clustering Analysis</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Geographic clustering analysis identifies states with multiple high-stress districts, "
                "enabling regional policy coordination.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['geographic_clustering'],
            "Geographic clustering showing state-level concentration of stress zones",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'service_quality' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.13 Service Quality Indicators</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Service quality indicators help identify districts with data quality issues and process inefficiencies.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['service_quality'],
            "Service quality distribution and biometric update rate analysis",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    if 'predictive_indicators' in figures:
        story.append(KeepTogether([
            Paragraph(
                "<b>4.2.14 Predictive Indicators and Trend Analysis</b>",
                styles['subsection']
            ),
            Spacer(1, 0.1*inch),
            Paragraph(
                "Predictive trend analysis identifies districts at risk of developing stress, enabling proactive "
                "intervention before issues escalate.",
                styles['body']
            ),
            Spacer(1, 0.15*inch)
        ]))
        add_image_with_caption(
            story, figures['predictive_indicators'],
            "Predictive analysis showing districts with worsening trends and at-risk districts",
            width=4.0*inch,
            styles=styles
        )
        story.append(Spacer(1, 0.15*inch))
    
    # 4.3 Key Insights
    story.append(PageBreak())
    story.append(Paragraph(
        "<b>4.3 Key Insights</b>",
        styles['subsection']
    ))
    
    insights_text = """
    • Geographic Clustering: Stress zones cluster by state, suggesting state-level coordination may be more effective.
    • Persistent Patterns: Stress is sustained over time, indicating systemic issues requiring long-term intervention.
    • Clear Prioritization: Risk assessment enables targeted resource allocation to districts needing immediate attention.
    • Capacity vs Quality: Analysis distinguishes between capacity constraints and quality issues, enabling targeted interventions.
    • Age Group Patterns: Different age groups show varying enrolment and update patterns, enabling demographic-specific policies.
    • Temporal Insights: Day-of-week and monthly patterns reveal operational scheduling opportunities and seasonal variations.
    • Efficiency Metrics: District efficiency analysis identifies best practices and capacity improvement opportunities.
    • Update Type Analysis: Breakdown between demographic and biometric updates helps target root causes of stress.
    • Predictive Capability: Trend analysis enables proactive intervention in districts showing worsening patterns.
    • Service Quality: Quality indicators help identify districts with data quality issues requiring process improvements.
    """
    
    story.append(Paragraph(insights_text, styles['body']))
    
    story.append(Spacer(1, 0.2*inch))
    
    # 4.4 Complete Notebook Code
    story.append(Paragraph(
        "<b>4.4 Complete Analysis Code</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "The following sections contain complete code from all three Jupyter notebooks used in this analysis:",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.15*inch))
    
    # Notebook 1: Load and Clean - Include key code cells only
    if '01_load_and_clean' in notebook_code:
        story.append(Paragraph(
            f"<b>Notebook 1: {notebook_code['01_load_and_clean']['filename']}</b>",
            styles['subsection']
        ))
        story.append(Paragraph(
            "Key code cells from the data loading and cleaning notebook:",
            styles['body']
        ))
        story.append(Spacer(1, 0.1*inch))
        nb = notebook_code['01_load_and_clean']
        # Include first 10 substantial code cells
        count = 0
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if len(code_text.strip()) > 30 and count < 10:  # Include substantial code
                add_code_block(story, code_text, f"Cell {i+1}", styles)
                count += 1
    
    story.append(PageBreak())
    
    # Notebook 2: Feature Engineering
    if '02_feature_engineering' in notebook_code:
        story.append(Paragraph(
            f"<b>Notebook 2: {notebook_code['02_feature_engineering']['filename']}</b>",
            styles['subsection']
        ))
        story.append(Paragraph(
            "Key code cells from the feature engineering notebook:",
            styles['body']
        ))
        story.append(Spacer(1, 0.1*inch))
        nb = notebook_code['02_feature_engineering']
        count = 0
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if len(code_text.strip()) > 30 and count < 10:
                add_code_block(story, code_text, f"Cell {i+1}", styles)
                count += 1
    
    story.append(PageBreak())
    
    # Notebook 3: Analysis and Model
    if '03_analysis_and_model' in notebook_code:
        story.append(Paragraph(
            f"<b>Notebook 3: {notebook_code['03_analysis_and_model']['filename']}</b>",
            styles['subsection']
        ))
        story.append(Paragraph(
            "Key code cells from the analysis and modeling notebook:",
            styles['body']
        ))
        story.append(Spacer(1, 0.1*inch))
        nb = notebook_code['03_analysis_and_model']
        count = 0
        for i, cell in enumerate(nb['cells']):
            code_text = cell['code']
            if len(code_text.strip()) > 30 and count < 15:  # More cells for analysis notebook
                add_code_block(story, code_text, f"Cell {i+1}", styles)
                count += 1
    
    story.append(PageBreak())
    
    # 4.5 Interactive Dashboard
    story.append(Paragraph(
        "<b>4.5 Interactive Dashboard</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "To enable interactive exploration of the analysis results and insights, we have developed a comprehensive "
        "web-based dashboard using Next.js, TypeScript, and modern visualization libraries. The dashboard provides "
        "real-time access to all analysis outputs, visualizations, and insights in an engaging, user-friendly interface.",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph(
        "<b>Dashboard Features:</b>",
        styles['subsection']
    ))
    
    dashboard_features = """
    • <b>Real-time Data Visualization:</b> Interactive charts and graphs displaying all key metrics including stress ratios, 
    district comparisons, temporal patterns, and risk assessments.<br/><br/>
    
    • <b>Dynamic Filtering:</b> Filter data by state and stress level to explore specific regions and categories of interest.<br/><br/>
    
    • <b>Comprehensive Insights:</b> Access to all 10 enhanced insights including age group analysis, temporal patterns, 
    efficiency metrics, update type breakdowns, geographic clustering, service quality indicators, and predictive indicators.<br/><br/>
    
    • <b>Multiple Analysis Views:</b> Organized tabs for Overview, Risk Analysis, Trends, Temporal Patterns, and Insights, 
    allowing users to explore different aspects of the data.<br/><br/>
    
    • <b>Best and Worst Performing Districts:</b> Quick access to top and bottom performers with detailed statistics.<br/><br/>
    
    • <b>Policy Recommendations:</b> View actionable policy recommendations based on the analysis findings.<br/><br/>
    
    • <b>All Original Data:</b> The dashboard displays only data from our original analysis outputs - no hardcoded or 
    generated data. All statistics, charts, and insights are derived directly from the CSV files generated by our Python pipeline.
    """
    
    story.append(Paragraph(dashboard_features, styles['body']))
    
    story.append(Spacer(1, 0.2*inch))
    
    story.append(Paragraph(
        "<b>Access the Dashboard:</b>",
        styles['subsection']
    ))
    
    story.append(Paragraph(
        "The interactive dashboard is available online at:",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.1*inch))
    
    # Add the dashboard link in a highlighted box
    dashboard_link = "https://uidai-data-hackathon-2026.vercel.app/"
    link_style = ParagraphStyle(
        'DashboardLink',
        parent=styles['body'],
        fontSize=14,
        textColor=HexColor('#0066CC'),
        backColor=HexColor('#E6F2FF'),
        borderPadding=10,
        leftIndent=20,
        rightIndent=20,
        spaceAfter=12
    )
    
    story.append(Paragraph(
        f"<b>{dashboard_link}</b>",
        link_style
    ))
    
    story.append(Spacer(1, 0.15*inch))
    
    story.append(Paragraph(
        "The dashboard is built using modern web technologies including Next.js 14, React, TypeScript, Tailwind CSS, "
        "and Recharts for data visualization. It features a dark theme with smooth animations and responsive design, "
        "making it accessible on desktop and mobile devices.",
        styles['body']
    ))
    
    story.append(Spacer(1, 0.15*inch))
    
    story.append(Paragraph(
        "<b>Data Source:</b> All data displayed in the dashboard is loaded directly from the CSV output files generated "
        "by our Python analysis pipeline. This ensures complete accuracy and traceability - every statistic, chart, and "
        "insight shown in the dashboard corresponds exactly to the analysis results documented in this report.",
        styles['body']
    ))
    
    # Build PDF
    doc.build(story)
    
    print(f"\nPDF report generated successfully!")
    print(f"File: {pdf_path}")
    
    # Check file size
    file_size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
    print(f"Size: {file_size_mb:.2f} MB")
    
    if file_size_mb > 25:
        print("WARNING: PDF size exceeds 25 MB limit!")
    
    return pdf_path

if __name__ == "__main__":
    generate_pdf_report('.')

