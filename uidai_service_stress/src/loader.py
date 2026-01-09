import os
import zipfile
import pandas as pd
import glob

def extract_zip(zip_path, extract_to):
    """Extracts a ZIP file to the specified directory if not already extracted."""
    if not os.path.exists(extract_to):
        os.makedirs(extract_to)
    
    # Check if directory is empty or barely populated
    if len(os.listdir(extract_to)) == 0:
        print(f"Extracting {zip_path} to {extract_to}...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print("Extraction complete.")
    else:
        print(f"Directory {extract_to} already contains files. Skipping extraction.")

def load_dataset(directory, source_type):
    """
    Reads and concatenates all CSVs in a directory.
    Adds a 'source_type' column.
    """
    all_files = glob.glob(os.path.join(directory, "**/*.csv"), recursive=True)
    if not all_files:
        print(f"No CSV files found in {directory}")
        return pd.DataFrame()
    
    df_list = []
    print(f"Loading {len(all_files)} CSVs for {source_type}...")
    for filename in all_files:
        try:
            df = pd.read_csv(filename)
            df_list.append(df)
        except Exception as e:
            print(f"Error reading {filename}: {e}")
            
    if df_list:
        combined_df = pd.concat(df_list, ignore_index=True)
        # combined_df['source_type'] = source_type # Optional, might not be needed if we merge by columns
        return combined_df
    else:
        return pd.DataFrame()

def get_data_paths():
    """Returns a dictionary of data paths."""
    # Assuming code is run from project root or checks relative paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    datasets_dir = os.path.join(base_dir, '..', 'datasets') 
    # Use the 'datasets' folder in the repo root if it exists, else assume local data folder
    
    # Correction: The workspace structure has `datasets` at `d:\target\git_folders\UIDAI-data-hackathon-2026\datasets`
    # and code is in `d:\target\git_folders\UIDAI-data-hackathon-2026\uidai_service_stress\src`
    
    # So from src, we go up two levels to get to repo root
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    datasets_path = os.path.join(repo_root, 'datasets')
    
    return {
        'enrolment': os.path.join(datasets_path, 'api_data_aadhar_enrolment.zip'),
        'demographic': os.path.join(datasets_path, 'api_data_aadhar_demographic.zip'),
        'biometric': os.path.join(datasets_path, 'api_data_aadhar_biometric.zip'),
        'output_dirs': {
            'enrolment': os.path.join(repo_root, 'uidai_service_stress', 'data', 'enrolment'),
            'demographic': os.path.join(repo_root, 'uidai_service_stress', 'data', 'demographic'),
            'biometric': os.path.join(repo_root, 'uidai_service_stress', 'data', 'biometric')
        }
    }
