from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
        PROJECT_ROOT
        / "data"
        / "DGA_clean_combined_1962.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 75)
print("A3 RANDOM FOREST - CLASS LEVEL DIAGNOSTICS")
print("=" * 75)

# ============================================================
# PHYSICAL FEATURE ENGINEERING
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

# Sum of the five gases available in the dataset
df["Total_5Gas"] = df[gas_columns].sum(axis=1)

safe_total = df["Total_5Gas"].replace(0, np.nan)

# Gas contribution features
df["H2_share"] = df["H2_ppm"] / safe_total
df["CH4_share"] = df["CH4_ppm"] / safe_total
df["C2H6_share"] = df["C2H6_ppm"] / safe_total
df["C2H4_share"] = df["C2H4_ppm"] / safe_total
df["C2H2_share"] = df["C2H2_ppm"] / safe_total

share_columns = [
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]

df[share_columns] = (
    df[share_columns]
    .replace([np.inf, -np.inf], np.nan)
    .fillna(0)
)

# ============================================================
# A3 FEATURES
# ============================================================

features = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm",

    "Ratio_CH4_H2",
    "Ratio_C2H2_C2H4",
    "Ratio_C2H4_C2H6",

    "Total_5Gas",
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]

target = "Fault_Class"

X = df[features]
y = df[target]

# ============================================================
# SAME 10-FOLD CV
# ============================================================

cv = StratifiedKFold(
    n_splits=10,
    shuffle=True,
    random_state=42
)

# ============================================================
# RANDOM FOREST
# ============================================================

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42
)

# ============================================================
# OUT-OF-FOLD PREDICTIONS
# ============================================================

predictions = cross_val_predict(
    model,
    X,
    y,
    cv=cv,
    n_jobs=-1
)

# ============================================================
# CLASSIFICATION REPORT
# ============================================================

report = classification_report(
    y,
    predictions,
    output_dict=True,
    zero_division=0
)

report_df = pd.DataFrame(report).T

print("\nCLASSIFICATION REPORT")
print(report_df.round(4))

# ============================================================
# CONFUSION MATRIX
# ============================================================

class_order = [
    "Normal",
    "PD",
    "D1",
    "D2",
    "T1",
    "T2",
    "T3"
]

cm = confusion_matrix(
    y,
    predictions,
    labels=class_order
)

cm_df = pd.DataFrame(
    cm,
    index=class_order,
    columns=class_order
)

print("\nCONFUSION MATRIX")
print(cm_df)

# ============================================================
# SAVE RESULTS
# ============================================================

report_file = (
        OUTPUT_DIR
        / "A3_RF_classification_report.csv"
)

cm_file = (
        OUTPUT_DIR
        / "A3_RF_confusion_matrix.csv"
)

prediction_file = (
        OUTPUT_DIR
        / "A3_RF_out_of_fold_predictions.csv"
)

report_df.to_csv(report_file)
cm_df.to_csv(cm_file)

pd.DataFrame({
    "Actual": y,
    "Predicted": predictions
}).to_csv(
    prediction_file,
    index=False
)

print("\nSaved:")
print(report_file)
print(cm_file)
print(prediction_file)

print("\n" + "=" * 75)
print("A3 DIAGNOSTICS COMPLETED")
print("=" * 75)