from pathlib import Path

import pandas as pd
import numpy as np

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier

from sklearn.metrics import (
    make_scorer,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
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
# LOAD DATASET
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 75)
print("DGA FYP - A1 RAW GAS BASELINE")
print("=" * 75)

# ============================================================
# A1 FEATURES
# ============================================================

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

print("\nDataset samples :", len(df))
print("Number features :", len(features))
print("Number classes  :", y.nunique())

print("\nA1 features:")
for feature in features:
    print("-", feature)

# ============================================================
# CROSS-VALIDATION
# ============================================================

cv = StratifiedKFold(
    n_splits=10,
    shuffle=True,
    random_state=42
)

# ============================================================
# SCORING
# ============================================================

scoring = {
    "accuracy": make_scorer(accuracy_score),

    "precision_macro": make_scorer(
        precision_score,
        average="macro",
        zero_division=0
    ),

    "recall_macro": make_scorer(
        recall_score,
        average="macro",
        zero_division=0
    ),

    "f1_macro": make_scorer(
        f1_score,
        average="macro",
        zero_division=0
    )
}

# ============================================================
# MODELS
# ============================================================

models = {

    # Tree model: scaling is not required
    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        random_state=42
    ),

    # SVM requires scaling
    "SVM-RBF": Pipeline([
        ("scaler", StandardScaler()),
        ("model", SVC(
            kernel="rbf"
        ))
    ]),

    # Tree model: scaling is not required
    "Decision Tree": DecisionTreeClassifier(
        random_state=42
    ),

    # kNN requires scaling
    "kNN": Pipeline([
        ("scaler", StandardScaler()),
        ("model", KNeighborsClassifier())
    ]),

    # MLP also requires scaling
    "MLP": Pipeline([
        ("scaler", StandardScaler()),
        ("model", MLPClassifier(
            hidden_layer_sizes=(100,),
            max_iter=3000,
            random_state=42
        ))
    ])
}

# ============================================================
# MODEL EVALUATION
# ============================================================

results = []

print("\nRunning 10-fold stratified cross-validation...")

for model_name, model in models.items():

    print("\n" + "-" * 75)
    print("MODEL:", model_name)
    print("-" * 75)

    cv_results = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=scoring,
        n_jobs=-1,
        return_train_score=False
    )

    accuracy_mean = np.mean(
        cv_results["test_accuracy"]
    )

    accuracy_std = np.std(
        cv_results["test_accuracy"],
        ddof=1
    )

    precision_mean = np.mean(
        cv_results["test_precision_macro"]
    )

    precision_std = np.std(
        cv_results["test_precision_macro"],
        ddof=1
    )

    recall_mean = np.mean(
        cv_results["test_recall_macro"]
    )

    recall_std = np.std(
        cv_results["test_recall_macro"],
        ddof=1
    )

    f1_mean = np.mean(
        cv_results["test_f1_macro"]
    )

    f1_std = np.std(
        cv_results["test_f1_macro"],
        ddof=1
    )

    print(
        f"Accuracy        : "
        f"{accuracy_mean:.4f} ± {accuracy_std:.4f}"
    )

    print(
        f"Macro Precision : "
        f"{precision_mean:.4f} ± {precision_std:.4f}"
    )

    print(
        f"Macro Recall    : "
        f"{recall_mean:.4f} ± {recall_std:.4f}"
    )

    print(
        f"Macro F1        : "
        f"{f1_mean:.4f} ± {f1_std:.4f}"
    )

    results.append({
        "Model": model_name,

        "Accuracy_Mean": accuracy_mean,
        "Accuracy_SD": accuracy_std,

        "Macro_Precision_Mean": precision_mean,
        "Macro_Precision_SD": precision_std,

        "Macro_Recall_Mean": recall_mean,
        "Macro_Recall_SD": recall_std,

        "Macro_F1_Mean": f1_mean,
        "Macro_F1_SD": f1_std
    })

# ============================================================
# SAVE RESULTS
# ============================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro_F1_Mean",
    ascending=False
)

output_file = (
        OUTPUT_DIR
        / "A1_raw_gas_baseline_results.csv"
)

results_df.to_csv(
    output_file,
    index=False
)

print("\n" + "=" * 75)
print("A1 BASELINE RESULTS")
print("=" * 75)

display_columns = [
    "Model",
    "Accuracy_Mean",
    "Macro_F1_Mean",
    "Macro_F1_SD"
]

print(
    results_df[display_columns]
    .round(4)
    .to_string(index=False)
)

print("\nSaved results:")
print(output_file)

print("\n" + "=" * 75)
print("A1 RAW GAS BASELINE COMPLETED")
print("=" * 75)