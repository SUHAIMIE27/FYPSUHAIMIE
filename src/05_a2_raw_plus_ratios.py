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
# LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 75)
print("DGA FYP - A2 RAW GAS + RATIO FEATURES")
print("=" * 75)

# ============================================================
# A2 FEATURE SET
# ============================================================

features = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm",
    "Ratio_CH4_H2",
    "Ratio_C2H2_C2H4",
    "Ratio_C2H4_C2H6"
]

target = "Fault_Class"

X = df[features]
y = df[target]

print("\nDataset samples :", len(df))
print("Number features :", len(features))
print("Number classes  :", y.nunique())

print("\nA2 features:")
for feature in features:
    print("-", feature)

# ============================================================
# SAME CROSS-VALIDATION AS A1
# ============================================================

cv = StratifiedKFold(
    n_splits=10,
    shuffle=True,
    random_state=42
)

# ============================================================
# SAME SCORING AS A1
# ============================================================

scoring = {
    "accuracy": make_scorer(
        accuracy_score
    ),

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
# SAME MODELS AS A1
# ============================================================

models = {

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        random_state=42
    ),

    "SVM-RBF": Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            SVC(
                kernel="rbf"
            )
        )
    ]),

    "Decision Tree": DecisionTreeClassifier(
        random_state=42
    ),

    "kNN": Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            KNeighborsClassifier()
        )
    ]),

    "MLP": Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            MLPClassifier(
                hidden_layer_sizes=(100,),
                max_iter=3000,
                random_state=42
            )
        )
    ])
}

# ============================================================
# EVALUATION
# ============================================================

results = []

print(
    "\nRunning 10-fold stratified "
    "cross-validation..."
)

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

    accuracy_sd = np.std(
        cv_results["test_accuracy"],
        ddof=1
    )

    precision_mean = np.mean(
        cv_results["test_precision_macro"]
    )

    precision_sd = np.std(
        cv_results["test_precision_macro"],
        ddof=1
    )

    recall_mean = np.mean(
        cv_results["test_recall_macro"]
    )

    recall_sd = np.std(
        cv_results["test_recall_macro"],
        ddof=1
    )

    f1_mean = np.mean(
        cv_results["test_f1_macro"]
    )

    f1_sd = np.std(
        cv_results["test_f1_macro"],
        ddof=1
    )

    print(
        f"Accuracy        : "
        f"{accuracy_mean:.4f} ± {accuracy_sd:.4f}"
    )

    print(
        f"Macro Precision : "
        f"{precision_mean:.4f} ± {precision_sd:.4f}"
    )

    print(
        f"Macro Recall    : "
        f"{recall_mean:.4f} ± {recall_sd:.4f}"
    )

    print(
        f"Macro F1        : "
        f"{f1_mean:.4f} ± {f1_sd:.4f}"
    )

    results.append({
        "Model": model_name,

        "Accuracy_Mean": accuracy_mean,
        "Accuracy_SD": accuracy_sd,

        "Macro_Precision_Mean":
            precision_mean,

        "Macro_Precision_SD":
            precision_sd,

        "Macro_Recall_Mean":
            recall_mean,

        "Macro_Recall_SD":
            recall_sd,

        "Macro_F1_Mean":
            f1_mean,

        "Macro_F1_SD":
            f1_sd
    })

# ============================================================
# RESULTS TABLE
# ============================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro_F1_Mean",
    ascending=False
)

output_file = (
        OUTPUT_DIR
        / "A2_raw_plus_ratios_results.csv"
)

results_df.to_csv(
    output_file,
    index=False
)

print("\n" + "=" * 75)
print("A2 RESULTS")
print("=" * 75)

print(
    results_df[
        [
            "Model",
            "Accuracy_Mean",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ]
    .round(4)
    .to_string(index=False)
)

# ============================================================
# A1 VS A2 COMPARISON
# ============================================================

a1_file = (
        OUTPUT_DIR
        / "A1_raw_gas_baseline_results.csv"
)

if a1_file.exists():

    a1 = pd.read_csv(a1_file)

    a1_compare = a1[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    a1_compare.columns = [
        "Model",
        "A1_Macro_F1",
        "A1_SD"
    ]

    a2_compare = results_df[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    a2_compare.columns = [
        "Model",
        "A2_Macro_F1",
        "A2_SD"
    ]

    comparison = pd.merge(
        a1_compare,
        a2_compare,
        on="Model"
    )

    comparison["Difference_A2_minus_A1"] = (
            comparison["A2_Macro_F1"]
            - comparison["A1_Macro_F1"]
    )

    comparison = comparison.sort_values(
        by="Difference_A2_minus_A1",
        ascending=False
    )

    comparison_file = (
            OUTPUT_DIR
            / "A1_vs_A2_comparison.csv"
    )

    comparison.to_csv(
        comparison_file,
        index=False
    )

    print("\n" + "=" * 75)
    print("A1 VS A2 MACRO-F1")
    print("=" * 75)

    print(
        comparison.round(4).to_string(
            index=False
        )
    )

    print("\nComparison saved:")
    print(comparison_file)

print("\nSaved A2 results:")
print(output_file)

print("\n" + "=" * 75)
print("A2 EXPERIMENT COMPLETED")
print("=" * 75)