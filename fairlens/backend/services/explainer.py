import shap
import pandas as pd

def run_shap(df, session, max_rows=5000):
    pred_col = session.get('prediction_col')
    protected_cols = session.get('protected_cols', [])
    
    if not pred_col:
        return {}
        
    # we need a dummy model since we already have predictions, but SHAP needs a model
    # Wait, if we just have predictions, how do we run SHAP? We need the actual model!
    # The hackathon plan says: "run_shap(model, df...)" 
    # BUT we don't have a model! We only have a CSV with a prediction column!
    # Ah, the plan assumes we have a proxy model or we just compute feature importance 
    # using a quick proxy model trained on df to predict pred_col.
    
    # Train a quick proxy LightGBM or Random Forest on the data to explain the predictions
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import LabelEncoder
    
    sample = df.sample(min(max_rows, len(df)), random_state=42)
    y_sample = sample[pred_col]
    # Fix: label_col is a string, not a list — build drop list safely
    label_col_val = session.get('label_col')
    cols_to_drop = [c for c in [pred_col, label_col_val] if c and c in sample.columns]
    X_sample = sample.drop(columns=cols_to_drop)
    
    # Handle categoricals quickly for the proxy model
    X_encoded = pd.DataFrame()
    for c in X_sample.columns:
        if pd.api.types.is_numeric_dtype(X_sample[c]):
            X_encoded[c] = X_sample[c].fillna(X_sample[c].median() if not pd.isna(X_sample[c].median()) else 0)
        else:
            X_encoded[c] = LabelEncoder().fit_transform(X_sample[c].astype(str))
            
    model = RandomForestRegressor(n_estimators=50, max_depth=5, random_state=42)
    model.fit(X_encoded, y_sample)
    
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_encoded)
    
    shap_explanations = {}
    
    for col in protected_cols:
        groups = sample[col].unique()
        for g in groups:
            idx = sample[col] == g
            if idx.sum() > 0:
                group_shap = abs(shap_values[idx]).mean(axis=0)
                # top 5
                top_indices = group_shap.argsort()[-5:][::-1]
                top_features = [X_encoded.columns[i] for i in top_indices]
                shap_explanations[f"{col}_{g}"] = top_features
                
    return shap_explanations
