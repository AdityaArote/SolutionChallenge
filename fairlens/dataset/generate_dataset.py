"""
generate_dataset.py
Synthetic loan approval dataset generator for FairLens.

Produces: dataset/loan_approval_synthetic.csv
Rows: 10,000
Schema: UCI Adult-inspired with documented, intentional bias injected for demo purposes.

BIAS DOCUMENTATION (transparency for hackathon judges):
  - Race "Black":     -12pp approval probability penalty
  - Race "Hispanic":  -8pp approval probability penalty
  - Gender "Female":  -5pp approval probability penalty
  These biases are injected INTENTIONALLY so FairLens can detect and flag them.
  The legitimate features (credit_score, income, loan_amount) are weighted fairly.

Run:
    cd fairlens/
    python dataset/generate_dataset.py
"""

import numpy as np
import pandas as pd
import os

np.random.seed(42)
N = 10_000

# ------------------------------------------------------------------ #
# Demographic features (protected attributes)
# ------------------------------------------------------------------ #
gender = np.random.choice(
    ["Male", "Female", "Non-binary"],
    N,
    p=[0.55, 0.40, 0.05],
)
race = np.random.choice(
    ["White", "Black", "Hispanic", "Asian", "Other"],
    N,
    p=[0.60, 0.13, 0.18, 0.06, 0.03],
)
age = np.random.randint(22, 70, N)

# ------------------------------------------------------------------ #
# Legitimate financial features
# ------------------------------------------------------------------ #
income = np.random.normal(65_000, 25_000, N).clip(15_000, 250_000).astype(int)
credit_score = np.random.normal(680, 80, N).clip(300, 850).astype(int)
loan_amount = np.random.normal(150_000, 60_000, N).clip(10_000, 500_000).astype(int)
education = np.random.choice(
    ["High School", "Bachelor", "Master", "PhD"],
    N,
    p=[0.35, 0.40, 0.20, 0.05],
)
employment_years = np.random.randint(0, 30, N)

# Zip code — intentionally included as a potential proxy feature for race
# (redlining pattern: certain zip codes correlate with race demographics)
zip_code = np.random.randint(10_000, 99_999, N)

# Add a soft zip↔race correlation to simulate redlining proxy signal
zip_bias = np.where(race == "Black", np.random.randint(10_000, 20_000, N),
           np.where(race == "Hispanic", np.random.randint(20_000, 35_000, N),
           np.random.randint(35_000, 99_999, N)))
zip_code = (zip_code * 0.4 + zip_bias * 0.6).astype(int).clip(10_000, 99_999)

# ------------------------------------------------------------------ #
# Base approval probability from legitimate features only
# ------------------------------------------------------------------ #
credit_norm = (credit_score - 300) / 550         # 0→1 (300→850)
income_norm = income / 250_000                   # 0→1
loan_norm = 1 - loan_amount / 500_000            # 0→1 (lower loan = better)
emp_norm = employment_years / 30                 # 0→1
edu_boost = np.where(education == "PhD", 0.05,
            np.where(education == "Master", 0.03,
            np.where(education == "Bachelor", 0.01, 0.0)))

base_prob = (
    0.35 * credit_norm +
    0.30 * income_norm +
    0.20 * loan_norm +
    0.10 * emp_norm +
    0.05 * (edu_boost / 0.05)   # normalize edu_boost contribution
).clip(0, 1)

# ------------------------------------------------------------------ #
# Inject documented, intentional bias (for FairLens demonstration)
# ------------------------------------------------------------------ #
bias_adj = np.zeros(N)
bias_adj += np.where(race == "Black",    -0.12, 0)
bias_adj += np.where(race == "Hispanic", -0.08, 0)
bias_adj += np.where(gender == "Female", -0.05, 0)

approval_prob = (base_prob + bias_adj).clip(0.02, 0.98)

# Binary outcome (simulate loan officer decision with some noise)
noise = np.random.normal(0, 0.03, N)
loan_approved = ((approval_prob + noise) >= 0.50).astype(int)

# ------------------------------------------------------------------ #
# Predicted probability column (simulates an ML model's output)
# ML model has learned the bias from historical decisions
# ------------------------------------------------------------------ #
model_noise = np.random.normal(0, 0.05, N)
model_prediction = (approval_prob + model_noise).clip(0.01, 0.99)

# ------------------------------------------------------------------ #
# Assemble DataFrame
# ------------------------------------------------------------------ #
df = pd.DataFrame({
    # Protected attributes
    "age":              age,
    "gender":           gender,
    "race":             race,
    # Financial features
    "income":           income,
    "credit_score":     credit_score,
    "loan_amount":      loan_amount,
    "education":        education,
    "employment_years": employment_years,
    "zip_code":         zip_code,
    # Labels and predictions
    "approval_probability": approval_prob.round(4),
    "model_prediction":     model_prediction.round(4),
    "loan_approved":        loan_approved,
})

# ------------------------------------------------------------------ #
# Save
# ------------------------------------------------------------------ #
output_dir = os.path.join(os.path.dirname(__file__))
output_path = os.path.join(output_dir, "loan_approval_synthetic.csv")
df.to_csv(output_path, index=False)

# ------------------------------------------------------------------ #
# Summary statistics
# ------------------------------------------------------------------ #
print(f"\n{'='*55}")
print(f"  FairLens Synthetic Dataset — Generated Successfully")
print(f"{'='*55}")
print(f"  Rows:           {N:,}")
print(f"  Output path:    {output_path}")
print(f"\n  Overall approval rate: {loan_approved.mean():.1%}")
print(f"\n  Approval rate by RACE:")
for r in ["White", "Black", "Hispanic", "Asian", "Other"]:
    mask = race == r
    rate = loan_approved[mask].mean()
    n = mask.sum()
    print(f"    {r:<12}: {rate:.1%}  (n={n:,})")
print(f"\n  Approval rate by GENDER:")
for g in ["Male", "Female", "Non-binary"]:
    mask = gender == g
    rate = loan_approved[mask].mean()
    n = mask.sum()
    print(f"    {g:<12}: {rate:.1%}  (n={n:,})")
print(f"\n  Injected bias (documented):")
print(f"    Race Black:    -12pp  |  Race Hispanic: -8pp")
print(f"    Gender Female: -5pp")
print(f"\n  FairLens config for this dataset:")
print(f"    protected_cols: ['gender', 'race']")
print(f"    label_col:      'loan_approved'")
print(f"    prediction_col: 'model_prediction'")
print(f"{'='*55}\n")
