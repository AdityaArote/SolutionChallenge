import pandas as pd
import numpy as np

def process_upload(file_path: str):
    warnings = []
    
    # Read the file
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        raise ValueError(f"Failed to read CSV: {e}")
        
    num_cols = len(df.columns)
    if num_cols > 50:
        raise ValueError("Dataset has more than 50 columns. Max 50 allowed.")
        
    num_rows = len(df)
    if num_rows > 500000:
        warnings.append(f"Dataset has {num_rows} rows (>500k). Only a subset will be processed or it may take very long.")
        
    null_rates = df.isnull().mean()
    for col, rate in null_rates.items():
        if rate > 0.0:
            warnings.append(f"Column '{col}' has {rate:.1%} null values.")
            
    columns = df.columns.tolist()
    return columns, warnings

def validate_configure(dataset_path: str, prediction_col: str, label_col: str, protected_cols: list):
    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        return f"Could not read dataset: {e}"
        
    cols = df.columns.tolist()
    
    if prediction_col and prediction_col not in cols:
        return f"Prediction column '{prediction_col}' not found."
        
    if label_col and label_col not in cols:
        return f"Label column '{label_col}' not found."
        
    if not protected_cols:
        return "At least one protected column must be selected."
        
    for col in protected_cols:
        if col not in cols:
            return f"Protected column '{col}' not found."
            
    if prediction_col:
        # Check for soft probability scores (0.0 to 1.0)
        col_data = df[prediction_col].dropna()
        if not pd.api.types.is_numeric_dtype(col_data):
            return "Prediction column must be numeric (probabilities)."
            
        min_val, max_val = col_data.min(), col_data.max()
        if min_val < 0.0 or max_val > 1.0:
            # Need soft probabilities to support threshold slider
            pass # warning should be given or strict error? Plan says "Enforce this in upload validation"
            return "Prediction column must contain soft probability scores between 0.0 and 1.0."

    return None
