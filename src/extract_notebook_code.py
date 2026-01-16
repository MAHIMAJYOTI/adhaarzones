"""
Helper module to extract code from Jupyter notebooks for inclusion in PDF report.
"""

import json
import os

def extract_code_from_notebook(notebook_path):
    """
    Extract all code cells from a Jupyter notebook.
    
    Parameters:
    -----------
    notebook_path : str
        Path to the .ipynb file
    
    Returns:
    --------
    list of dict
        List of code cells with their content and metadata
    """
    if not os.path.exists(notebook_path):
        return []
    
    with open(notebook_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    code_cells = []
    for i, cell in enumerate(nb.get('cells', [])):
        if cell.get('cell_type') == 'code':
            source = cell.get('source', [])
            if isinstance(source, list):
                code = ''.join(source)
            else:
                code = source
            
            # Skip empty cells
            if code.strip():
                code_cells.append({
                    'cell_index': i,
                    'code': code,
                    'execution_count': cell.get('execution_count'),
                    'outputs': cell.get('outputs', [])
                })
    
    return code_cells

def get_all_notebook_code(notebooks_dir='notebooks'):
    """
    Extract code from all notebooks in the directory.
    
    Returns:
    --------
    dict
        Dictionary mapping notebook names to their code cells
    """
    notebooks = {
        '01_load_and_clean': '01_load_and_clean.ipynb',
        '02_feature_engineering': '02_feature_engineering.ipynb',
        '03_analysis_and_model': '03_analysis_and_model.ipynb'
    }
    
    all_code = {}
    for key, filename in notebooks.items():
        notebook_path = os.path.join(notebooks_dir, filename)
        code_cells = extract_code_from_notebook(notebook_path)
        if code_cells:
            all_code[key] = {
                'filename': filename,
                'cells': code_cells
            }
    
    return all_code

def format_code_for_pdf(code_text, max_width=80):
    """
    Format code text for PDF display (basic formatting).
    
    Parameters:
    -----------
    code_text : str
        Raw code text
    max_width : int
        Maximum line width (for wrapping if needed)
    
    Returns:
    --------
    str
        Formatted code text
    """
    # Basic formatting - preserve indentation
    lines = code_text.split('\n')
    formatted_lines = []
    
    for line in lines:
        # Preserve leading whitespace
        formatted_lines.append(line)
    
    return '\n'.join(formatted_lines)



