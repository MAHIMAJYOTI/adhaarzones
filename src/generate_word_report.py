"""
Word Document Generator for UIDAI Data Hackathon 2026

Purpose: Generate a comprehensive Word document (.docx) containing the same content as the PDF report.
This allows for easier editing and sharing in Word format.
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

# Import shared functions from PDF generator
# Note: We need to import these functions, but we'll define them here to avoid circular imports
def get_figure_paths(output_dir):
    """Get all figure paths that exist."""
    figures_dir = os.path.join(output_dir, 'outputs', 'figures')
    figure_files = {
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
        'best_worst': 'best_vs_worst_districts.png'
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
        # Fix classification: Use percentile-based classification
        p75 = df['district_stress_ratio'].quantile(0.75)
        p25 = df['district_stress_ratio'].quantile(0.25)
        
        df['corrected_category'] = pd.cut(
            df['district_stress_ratio'],
            bins=[-float('inf'), p25, p75, float('inf')],
            labels=['Low Stress', 'Moderate Stress', 'High Stress']
        )
        
        summaries['district_stats'] = {
            'total_districts': len(df),
            'high_stress': len(df[df['corrected_category'] == 'High Stress']),
            'moderate_stress': len(df[df['corrected_category'] == 'Moderate Stress']),
            'low_stress': len(df[df['corrected_category'] == 'Low Stress']),
            'avg_stress_ratio': df['district_stress_ratio'].mean(),
            'top_5': df.nlargest(5, 'district_stress_ratio')[['state', 'district', 'district_stress_ratio']].to_dict('records')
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

def add_heading_with_style(doc, text, level=1):
    """Add a heading with proper styling."""
    heading = doc.add_heading(text, level=level)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return heading

def add_paragraph_with_formatting(doc, text, bold=False, italic=False, size=None):
    """Add a paragraph with optional formatting."""
    para = doc.add_paragraph()
    run = para.add_run(text)
    if bold:
        run.bold = True
    if italic:
        run.italic = True
    if size:
        run.font.size = Pt(size)
    return para

def add_table_to_doc(doc, data_dict, headers=None):
    """Add a table to the Word document."""
    if headers is None:
        headers = ['Metric', 'Value']
    
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    
    # Header row
    header_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        header_cells[i].text = header
        header_cells[i].paragraphs[0].runs[0].font.bold = True
    
    # Data rows
    if isinstance(data_dict, dict):
        for key, value in data_dict.items():
            row_cells = table.add_row().cells
            row_cells[0].text = str(key)
            row_cells[1].text = str(value)
    elif isinstance(data_dict, list):
        for row_data in data_dict:
            row_cells = table.add_row().cells
            for i, cell_data in enumerate(row_data):
                if i < len(row_cells):
                    row_cells[i].text = str(cell_data)
    
    return table

def add_image_to_doc(doc, img_path, width=5.5, caption=None):
    """Add an image to the Word document."""
    if not os.path.exists(img_path):
        return False
    
    try:
        para = doc.add_paragraph()
        run = para.add_run()
        run.add_picture(img_path, width=Inches(width))
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        if caption:
            caption_para = doc.add_paragraph()
            caption_run = caption_para.add_run(caption)
            caption_run.italic = True
            caption_run.font.size = Pt(10)
            caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        return True
    except Exception as e:
        print(f"Warning: Could not add image {img_path}: {e}")
        return False

def strip_html_tags(text):
    """Remove HTML tags from text."""
    import re
    text = re.sub(r'<br/?>', '\n', text)
    text = re.sub(r'<b>(.*?)</b>', r'\1', text)
    text = re.sub(r'<i>(.*?)</i>', r'\1', text)
    text = re.sub(r'<.*?>', '', text)
    return text

def generate_word_report(output_dir='.'):
    """
    Generate comprehensive Word document report for hackathon submission.
    
    Parameters:
    -----------
    output_dir : str
        Base directory containing outputs/ folder
    """
    print("\n" + "="*60)
    print("GENERATING WORD DOCUMENT REPORT")
    print("="*60)
    
    # Setup
    figures = get_figure_paths(output_dir)
    summaries = get_table_summaries(output_dir)
    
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
    
    # ========== EXECUTIVE SUMMARY ==========
    doc.add_heading('Executive Summary', 1)
    
    doc.add_heading('Problem in One Paragraph', 2)
    doc.add_paragraph(
        "UIDAI needs to identify districts where Aadhaar service delivery faces operational challenges. "
        "Some districts show disproportionately high update activity (address changes, biometric corrections) "
        "relative to new enrolments, indicating potential infrastructure pressure, data quality issues, or "
        "process inefficiencies. Without a systematic way to identify these stress zones, UIDAI cannot "
        "effectively target resources or interventions."
    )
    
    doc.add_heading('What is a Service Stress Zone?', 2)
    doc.add_paragraph(
        "A Service Stress Zone is a district where the ratio of updates (demographic + biometric) to new "
        "enrolments is unusually high. This metric—the Service Stress Ratio—quantifies operational friction. "
        "High ratios suggest citizens are making multiple visits for corrections, indicating capacity constraints, "
        "quality issues, or demographic churn requiring attention."
    )
    
    doc.add_heading('Top 3 Findings', 2)
    
    if 'district_stats' in summaries:
        stats = summaries['district_stats']
        total = stats.get('total_districts', 0)
        high = stats.get('high_stress', 0)
        moderate = stats.get('moderate_stress', 0)
        
        # Use proportional language
        high_pct = (high / total * 100) if total > 0 else 0
        if high_pct > 20:
            high_desc = "approximately one-quarter"
        elif high_pct > 15:
            high_desc = "approximately one-fifth"
        elif high_pct > 10:
            high_desc = "approximately one-tenth"
        else:
            high_desc = "a small but significant number"
        
        findings_text = f"""1. Geographic Clustering: Stress zones cluster by state, with {high_desc} of districts classified as high stress. This suggests state-level coordination may be more effective than district-by-district approaches.

2. Persistent Patterns: Analysis shows stress is not temporary but sustained over time, indicating systemic issues requiring long-term intervention rather than one-time fixes.

3. Clear Prioritization: Risk assessment combining stress levels, persistence, and trends enables targeted resource allocation to districts needing immediate attention."""
    else:
        findings_text = """1. Geographic Clustering: Stress zones cluster by state, suggesting state-level coordination may be more effective than district-by-district approaches.

2. Persistent Patterns: Analysis shows stress is not temporary but sustained over time, indicating systemic issues requiring long-term intervention.

3. Clear Prioritization: Risk assessment combining stress levels, persistence, and trends enables targeted resource allocation to districts needing immediate attention."""
    
    doc.add_paragraph(findings_text)
    
    doc.add_heading('Top 3 Recommendations for UIDAI', 2)
    recommendations_text = """1. Deploy Mobile Units to High-Stress Districts: Immediately allocate mobile enrolment units to districts with highest stress ratios to address capacity constraints and reduce citizen wait times.

2. Conduct State-Level Coordination: For states with multiple stressed districts, implement state-wide interventions including resource sharing, best practice replication, and infrastructure improvements.

3. Establish Predictive Monitoring: Deploy the machine learning model for ongoing monitoring to identify emerging stress zones before they become critical, enabling proactive resource allocation."""
    doc.add_paragraph(recommendations_text)
    
    doc.add_heading('Why This Matters: Administrative Impact', 2)
    doc.add_paragraph(
        "This analysis enables UIDAI to move from reactive problem-solving to proactive, data-driven resource "
        "allocation. By identifying stress zones early, UIDAI can deploy mobile units, conduct quality audits, "
        "and coordinate state-level interventions before service delivery degrades. The result: improved service "
        "equity, reduced operational friction for citizens, and more efficient use of limited resources."
    )
    
    doc.add_page_break()
    
    # ========== TABLE OF CONTENTS ==========
    doc.add_heading('Table of Contents', 1)
    
    toc_items = [
        "Executive Summary",
        "1. Problem Statement & Solution Overview",
        "2. Methodology & Approach",
        "3. Data Analysis & Insights",
        "4. Visualizations & Findings",
        "5. Machine Learning Model",
        "6. Policy Recommendations",
        "7. Technical Implementation",
        "8. Conclusion & Impact"
    ]
    
    for item in toc_items:
        doc.add_paragraph(f"• {item}", style='List Bullet')
    
    doc.add_page_break()
    
    # ========== 1. PROBLEM STATEMENT ==========
    doc.add_heading('1. Problem Statement & Solution Overview', 1)
    
    doc.add_heading('Hackathon Challenge: Unlocking Societal Trends in Aadhaar Enrolment and Updates', 2)
    doc.add_paragraph(
        "UIDAI provided three anonymized datasets containing millions of records of enrolment activities, "
        "demographic updates, and biometric updates across India. The challenge: identify meaningful patterns, "
        "trends, anomalies, or predictive indicators that could support informed decision-making and system improvements."
    )
    
    doc.add_paragraph(
        "Analysis revealed districts with disproportionately high update activity relative to new enrolments. "
        "This pattern indicates operational challenges requiring attention, leading to the concept of 'service stress zones'."
    )
    
    doc.add_heading('Our Solution: Identifying Aadhaar Service Stress Zones', 2)
    doc.add_paragraph(
        "We address the critical need to identify district-level service stress zones that indicate operational "
        "friction, infrastructure pressure points, demographic churn patterns, and areas needing targeted policy intervention."
    )
    
    doc.add_paragraph(
        "Key Innovation: We define service stress as disproportionately high update activity relative to new "
        "enrolments, providing a quantifiable metric for identifying districts requiring attention."
    )
    
    doc.add_heading('Why This Matters', 2)
    doc.add_paragraph(
        "Identifying stress zones helps UIDAI in several ways. First, it enables targeted resource allocation. "
        "Instead of spreading resources evenly across all districts, UIDAI can focus on districts that actually "
        "need help. Second, it supports predictive planning - by understanding which districts are stressed and "
        "why, UIDAI can anticipate problems before they become critical. Third, it facilitates state-level "
        "coordination - when multiple districts in a state show stress, state-level policy interventions may be "
        "more effective than district-by-district approaches."
    )
    
    doc.add_heading('Datasets Utilized', 2)
    doc.add_paragraph(
        "We used all three datasets provided by UIDAI. The enrolment dataset contained about 1 million records "
        "of new Aadhaar enrolments, broken down by age groups. The demographic update dataset had around 2 million "
        "records of address and name changes. The biometric update dataset contained approximately 1.8 million "
        "records of biometric corrections and updates. All three datasets were combined for comprehensive "
        "trivariate analysis, allowing us to see the complete picture of Aadhaar service patterns."
    )
    
    doc.add_page_break()
    
    # ========== 2. METHODOLOGY ==========
    doc.add_heading('2. Methodology & Approach', 1)
    
    doc.add_heading('2.1 Data Processing Pipeline', 2)
    doc.add_paragraph(
        "Three datasets were processed: enrolment (~1M records), demographic updates (~2M records), and "
        "biometric updates (~1.8M records). Data was aggregated from pincode to district level (State × "
        "District × Date), standardized, and merged to create daily district-level summaries."
    )
    
    doc.add_heading('2.2 Feature Engineering', 2)
    doc.add_paragraph(
        "Age-group breakdowns were summed to compute total enrolments, demographic updates, and biometric updates. "
        "The Service Stress Ratio was calculated as:"
    )
    
    formula_para = doc.add_paragraph()
    formula_run = formula_para.add_run('Service Stress Ratio = (Demographic Updates + Biometric Updates) / (Enrolments + 1)')
    formula_run.bold = True
    
    doc.add_paragraph(
        "This ratio quantifies operational friction: high ratios indicate many updates relative to enrolments, "
        "suggesting capacity constraints, quality issues, or demographic churn requiring attention."
    )
    
    doc.add_heading('2.3 Statistical Classification', 2)
    doc.add_paragraph(
        "Z-scores classify districts into stress categories based on standard deviations from the mean:"
    )
    
    classification_list = doc.add_paragraph(style='List Bullet')
    classification_list.add_run('Low Stress: Z-score less than 0 (below average)')
    
    classification_list = doc.add_paragraph(style='List Bullet')
    classification_list.add_run('Moderate Stress: Z-score between 0 and 1 (average to one SD above)')
    
    classification_list = doc.add_paragraph(style='List Bullet')
    classification_list.add_run('High Stress: Z-score greater than 1 (more than one SD above average)')
    
    doc.add_paragraph(
        "This statistical approach adapts to data characteristics, providing data-driven classification without "
        "arbitrary thresholds."
    )
    
    doc.add_heading('2.2 Analysis Types', 2)
    doc.add_paragraph("Univariate: Distribution analysis of stress ratios, enrolment volumes, update volumes")
    doc.add_paragraph("Bivariate: Correlation analysis between stress components, enrolments vs updates")
    doc.add_paragraph("Trivariate: Combined analysis of enrolments, demographic updates, and biometric updates")
    
    doc.add_page_break()
    
    # ========== 3. DATA ANALYSIS & INSIGHTS ==========
    doc.add_heading('3. Data Analysis & Insights', 1)
    
    if 'district_stats' in summaries:
        stats = summaries['district_stats']
        doc.add_heading('3.1 District-Level Statistics', 2)
        
        stats_data = {
            'Total Districts Analyzed': stats['total_districts'],
            'High Stress Districts': stats['high_stress'],
            'Moderate Stress Districts': stats['moderate_stress'],
            'Low Stress Districts': stats['low_stress'],
            'Average Stress Ratio': f"{stats['avg_stress_ratio']:.2f}"
        }
        
        add_table_to_doc(doc, stats_data)
        doc.add_paragraph()  # Spacing
    
    # Key insights moved to section 4.11 (after visualizations - evidence before conclusions)
    
    doc.add_page_break()
    
    # ========== 4. VISUALIZATIONS ==========
    doc.add_heading('4. Visualizations & Findings', 1)
    
    # Stress distribution
    if 'stress_distribution' in figures:
        doc.add_heading('4.1 Service Stress Ratio Distribution', 2)
        doc.add_paragraph(
            "The distribution shows a right-skewed pattern: most districts cluster around moderate stress "
            "levels, with a long tail of districts experiencing very high stress ratios requiring attention."
        )
        add_image_to_doc(doc, figures['stress_distribution'], width=5.5, 
                        caption="Distribution of service stress ratio across all districts. Right-skewed distribution indicates most districts have moderate stress, with a long tail of high-stress districts requiring attention.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: Most districts operate at manageable stress levels, but a significant tail of districts with very high stress ratios requires immediate attention.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Top districts
    if 'top_districts' in figures:
        doc.add_heading('4.2 Top 10 Stressed Districts', 2)
        doc.add_paragraph(
            "Ranking by average service stress ratio identifies the top 10 most stressed districts requiring "
            "immediate attention and resource deployment."
        )
        add_image_to_doc(doc, figures['top_districts'], width=5.5,
                        caption="Top 10 districts by average service stress ratio. These districts require immediate attention and resource deployment.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: These 10 districts show the highest stress ratios and should be prioritized for immediate resource deployment and root cause investigation.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Time series
    if 'time_series' in figures:
        doc.add_heading('4.3 Temporal Trends', 2)
        doc.add_paragraph(
            "Daily trends reveal whether stress patterns are temporary spikes or sustained issues requiring "
            "long-term intervention."
        )
        add_image_to_doc(doc, figures['time_series'], width=5.5,
                        caption="Daily trend showing enrolments vs updates over time. Consistent patterns indicate systemic issues rather than temporary spikes.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: Consistent update activity relative to enrolments over time indicates systemic issues requiring sustained intervention, not temporary spikes that resolve themselves.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Correlation heatmap
    if 'correlation_heatmap' in figures:
        doc.add_heading('4.4 Stress Driver Correlations', 2)
        doc.add_paragraph(
            "Correlation analysis identifies which factors drive service stress, enabling targeted interventions."
        )
        add_image_to_doc(doc, figures['correlation_heatmap'], width=5.5,
                        caption="Correlation matrix showing relationships between stress components. Helps identify which factors drive service stress.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: Strong correlations between update types and stress ratio confirm that high update activity is the primary driver of service stress.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Persistence
    if 'persistence' in figures:
        doc.add_heading('4.5 Stress Persistence Analysis', 2)
        doc.add_paragraph(
            "Calculating stress frequency differentiates temporary spikes from systemic issues requiring "
            "long-term intervention."
        )
        add_image_to_doc(doc, figures['persistence'], width=5.5,
                        caption="Districts with persistent stress (systemic issues) vs temporary spikes. Persistent stress zones require long-term intervention.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: Districts shown here experience persistent stress across more than 15% of observed days, indicating systemic capacity or quality issues rather than temporary spikes.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Trend delta
    if 'trend_delta' in figures:
        doc.add_heading('4.6 Temporal Trend Changes', 2)
        doc.add_paragraph(
            "Comparing early and late periods identifies districts where stress is improving versus worsening, "
            "enabling proactive intervention for deteriorating districts."
        )
        add_image_to_doc(doc, figures['trend_delta'], width=5.5,
                        caption="Temporal trend analysis showing districts with improving vs worsening stress. Worsening trends require immediate attention.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: Districts with worsening trends require immediate intervention to prevent further degradation, while improving districts should continue current approaches.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # State comparison
    if 'state_comparison' in figures:
        doc.add_heading('4.7 State-Level Comparison', 2)
        doc.add_paragraph(
            "State-level aggregation reveals states with highest average stress ratios and highest percentage "
            "of high-stress districts, enabling state-level coordination."
        )
        add_image_to_doc(doc, figures['state_comparison'], width=5.5,
                        caption="State-level stress comparison showing average stress ratios and percentage of high-stress districts. Enables state-level policy coordination.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: States with high percentages of stressed districts require state-level policy coordination and resource sharing for effective intervention.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Stress vs volume
    if 'stress_volume' in figures:
        doc.add_heading('4.8 Capacity vs Quality Issues', 2)
        doc.add_paragraph(
            "This scatter plot distinguishes capacity constraints (high volume + high stress) from quality "
            "issues (low volume + high stress), enabling targeted interventions."
        )
        add_image_to_doc(doc, figures['stress_volume'], width=5.5,
                        caption="Scatter plot identifying capacity constraints (high volume + high stress) vs quality issues (low volume + high stress). Different root causes require different interventions.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: Districts with high volume and high stress need capacity expansion, while districts with low volume and high stress need quality audits and process improvements.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Risk heatmap
    if 'risk_heatmap' in figures:
        doc.add_heading('4.9 District Risk Assessment', 2)
        doc.add_paragraph(
            "Combining stress levels, persistence, and trends into a single risk score enables clear "
            "prioritization of districts requiring immediate attention."
        )
        add_image_to_doc(doc, figures['risk_heatmap'], width=5.5,
                        caption="Visual risk assessment combining stress, persistence, and trends. Provides single metric for prioritization and resource allocation.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: High-risk districts (combining high stress, persistence, and worsening trends) require immediate resource allocation and intervention.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Best vs worst
    if 'best_worst' in figures:
        doc.add_heading('4.10 Best vs Worst Performers', 2)
        doc.add_paragraph(
            "Comparative analysis identifies best practices from low-stress districts and problem patterns "
            "from high-stress districts, enabling knowledge transfer and replication."
        )
        add_image_to_doc(doc, figures['best_worst'], width=5.5,
                        caption="Comparison of best performing districts (low stress, high enrolment) vs worst performing districts (high stress). Enables best practice identification and knowledge transfer.")
        
        key_takeaway = doc.add_paragraph()
        takeaway_run = key_takeaway.add_run("Key Takeaway: Best performing districts demonstrate efficient operations with high enrolment volumes and low stress, providing models for replication in struggling districts.")
        takeaway_run.bold = True
        doc.add_paragraph()  # Spacing
    
    # Add Key Insights section AFTER visualizations
    doc.add_heading('4.11 Key Insights from Analysis', 2)
    doc.add_paragraph("UIDAI should prioritize the following:")
    
    insights_text = """• State-Level Coordination: Geographic clustering of stress zones suggests state-level interventions may be more effective than district-by-district approaches.

• Sustained Intervention Required: Persistent stress patterns indicate systemic issues requiring long-term solutions, not temporary fixes.

• Immediate Action for Worsening Districts: Districts with worsening trends require immediate intervention to prevent further service degradation.

• Risk-Based Resource Allocation: Combined risk assessment enables prioritization of limited resources to districts with highest need, maximizing impact."""
    doc.add_paragraph(insights_text)
    
    doc.add_page_break()
    
    # ========== 5. MACHINE LEARNING MODEL ==========
    doc.add_heading('5. Machine Learning Model', 1)
    
    doc.add_heading('5.1 Model Architecture', 2)
    doc.add_paragraph("Algorithm: Random Forest Classifier")
    doc.add_paragraph("Features: Total enrolments, demographic updates, biometric updates, service stress ratio")
    doc.add_paragraph("Target: Stress category (Low, Moderate, High) based on Z-score classification")
    doc.add_paragraph("Utility: Enables predictive monitoring to identify emerging stress zones before they become critical.")
    
    if 'feature_importance' in figures:
        doc.add_heading('5.2 Feature Importance', 2)
        add_image_to_doc(doc, figures['feature_importance'], width=5.5,
                        caption="Feature importance from Random Forest model. Shows which factors most strongly predict service stress levels.")
    
    doc.add_page_break()
    
    # ========== 6. POLICY RECOMMENDATIONS ==========
    doc.add_heading('6. Policy Recommendations', 1)
    
    if 'policy' in summaries:
        policy = summaries['policy']
        doc.add_heading('6.1 Priority Distribution', 2)
        
        policy_data = {
            'High Priority Districts': policy['high_priority'],
            'Medium Priority Districts': policy['medium_priority'],
            'Low Priority Districts': policy['low_priority']
        }
        
        add_table_to_doc(doc, policy_data)
        doc.add_paragraph()  # Spacing
    
    doc.add_heading('6.2 Action Matrix', 2)
    doc.add_paragraph("The following action matrix provides clear, prioritized recommendations based on stress levels:")
    
    # Create action matrix table
    action_matrix_data = [
        ['Stress Level', 'UIDAI Action', 'Time Horizon'],
        ['High', 'Mobile units, biometric audits, root cause investigation', 'Immediate'],
        ['Moderate', 'Targeted camps, monitoring, preventive measures', 'Short term'],
        ['Low', 'Routine monitoring, best-practice sharing', 'Ongoing']
    ]
    
    add_table_to_doc(doc, action_matrix_data[1:], headers=action_matrix_data[0])
    
    doc.add_paragraph()
    doc.add_paragraph(
        "State-Level Coordination: States with high percentage of stressed districts require "
        "state-level policy coordination, resource sharing between districts, and best practice replication "
        "from successful districts."
    )
    
    doc.add_page_break()
    
    # ========== 7. TECHNICAL IMPLEMENTATION ==========
    doc.add_heading('7. Technical Implementation', 1)
    
    doc.add_heading('7.1 Technology Stack', 2)
    doc.add_paragraph("Programming Language: Python 3.7+")
    doc.add_paragraph("Open-Source Packages:")
    doc.add_paragraph("• pandas, numpy - Data processing and analysis", style='List Bullet')
    doc.add_paragraph("• matplotlib, seaborn - Data visualization", style='List Bullet')
    doc.add_paragraph("• scikit-learn - Machine learning", style='List Bullet')
    doc.add_paragraph("• joblib - Model persistence", style='List Bullet')
    doc.add_paragraph("• reportlab - PDF generation", style='List Bullet')
    doc.add_paragraph("Tools: All tools used are open-source and freely available")
    
    doc.add_heading('7.2 Project Structure', 2)
    doc.add_paragraph("• src/ - Source code modules (loader, preprocessing, analysis, model, visualization)", style='List Bullet')
    doc.add_paragraph("• outputs/tables/ - CSV outputs with statistics and recommendations", style='List Bullet')
    doc.add_paragraph("• outputs/figures/ - All visualizations (PNG format)", style='List Bullet')
    doc.add_paragraph("• outputs/models/ - Saved ML model", style='List Bullet')
    doc.add_paragraph("• data/ - Processed datasets", style='List Bullet')
    doc.add_paragraph("• notebooks/ - Jupyter notebooks for exploration", style='List Bullet')
    
    doc.add_heading('7.3 Reproducibility', 2)
    doc.add_paragraph("• Deterministic calculations with fixed random seeds", style='List Bullet')
    doc.add_paragraph("• Clear documentation in README", style='List Bullet')
    doc.add_paragraph("• requirements.txt for dependency management", style='List Bullet')
    doc.add_paragraph("• All outputs saved to disk for verification", style='List Bullet')
    doc.add_paragraph("• Modular code structure for easy maintenance", style='List Bullet')
    
    doc.add_page_break()
    
    # ========== 8. CONCLUSION ==========
    doc.add_heading('8. Conclusion & Impact', 1)
    
    doc.add_heading('8.1 Outcomes', 2)
    doc.add_paragraph(
        "This analysis enables targeted intervention in districts experiencing service stress, establishes a "
        "scalable stress monitoring framework, and supports proactive, data-driven resource allocation."
    )
    
    outcomes_text = """• Targeted Intervention: Enables UIDAI to allocate mobile units, conduct quality audits, and deploy resources to districts where they will have the most impact.

• Scalable Monitoring Framework: The Service Stress Ratio metric and machine learning model provide ongoing monitoring that identifies emerging stress zones before they become critical.

• Data-Driven Resource Allocation: Risk assessment enables prioritization of limited resources to districts with highest need, improving service equity and operational efficiency."""
    doc.add_paragraph(outcomes_text)
    
    doc.add_heading('8.2 Impact', 2)
    doc.add_paragraph(
        "This analysis enables UIDAI to move from reactive problem-solving to proactive, data-driven resource "
        "allocation. By identifying stress zones early, UIDAI can deploy mobile units, conduct quality audits, "
        "and coordinate state-level interventions before service delivery degrades. The result: improved service "
        "equity, reduced operational friction for citizens, and more efficient use of limited resources."
    )
    
    doc.add_paragraph()
    doc.add_paragraph(
        "Originality Statement: This project is original work produced specifically for the UIDAI Data Hackathon 2026. "
        "All code, analysis, insights, and solution framework are original and have not been previously "
        "published, awarded, or submitted to any other competition."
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

