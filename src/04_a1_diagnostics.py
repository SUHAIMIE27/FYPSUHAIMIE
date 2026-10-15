from pathlib import Path

import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix
)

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

features = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

target = "Fault_Class"

X = df[features]
y = df[target]

# ============================================================
# SAME CROSS-VALIDATION AS A1
# ============================================================

cv = StratifiedKFold(
    n_splits=10,
    shuffle=True,
    random_state=42
)

# ============================================================
# RANDOM FOREST BASELINE
# ============================================================

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42
)

print("=" * 75)
print("A1 RANDOM FOREST - CLASS LEVEL DIAGNOSTICS")
print("=" * 75)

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
        / "A1_RF_classification_report.csv"
)

cm_file = (
        OUTPUT_DIR
        / "A1_RF_confusion_matrix.csv"
)

predictions_file = (
        OUTPUT_DIR
        / "A1_RF_out_of_fold_predictions.csv"
)

report_df.to_csv(report_file)

cm_df.to_csv(cm_file)

prediction_df = pd.DataFrame({
    "Actual": y,
    "Predicted": predictions
})

prediction_df.to_csv(
    predictions_file,
    index=False
)

print("\nSaved:")
print(report_file)
print(cm_file)
print(predictions_file)

print("\n" + "=" * 75)
print("A1 DIAGNOSTICS COMPLETED")
print("=" * 75)
