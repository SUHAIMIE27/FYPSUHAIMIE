from pathlib import Path

import numpy as np
import pandas as pd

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
# 1. PATHS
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
# 2. LOAD DATASET
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 75)
print("DGA FYP - A3 PHYSICALLY ENGINEERED FEATURES")
print("=" * 75)

# ============================================================
# 3. RAW GAS COLUMNS
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

# ============================================================
# 4. PHYSICAL FEATURE ENGINEERING
# ============================================================

# NOTE:
# Standard TDCG is NOT calculated because CO is unavailable
# in the current dataset.
#
# Instead, Total_5Gas represents the sum of the five gases
# that are actually available.

df["Total_5Gas"] = df[gas_columns].sum(axis=1)

# Safe denominator.
# If Total_5Gas = 0, temporarily replace it with NaN.
safe_total = df["Total_5Gas"].replace(0, np.nan)

# Relative gas contribution features
df["H2_share"] = (
        df["H2_ppm"] / safe_total
)

df["CH4_share"] = (
        df["CH4_ppm"] / safe_total
)

df["C2H6_share"] = (
        df["C2H6_ppm"] / safe_total
)

df["C2H4_share"] = (
        df["C2H4_ppm"] / safe_total
)

df["C2H2_share"] = (
        df["C2H2_ppm"] / safe_total
)

# Engineered columns
physical_features = [
    "Total_5Gas",
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]

# Remove possible infinite values.
# Undefined shares caused by Total_5Gas = 0 are replaced with 0.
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
# 5. A3 FEATURE SET
# ============================================================

features = [
    # Raw gases - A1
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm",

    # Existing ratios - A2
    "Ratio_CH4_H2",
    "Ratio_C2H2_C2H4",
    "Ratio_C2H4_C2H6",

    # Physical features - A3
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

print("\nDataset samples :", len(df))
print("Number features :", len(features))
print("Number classes  :", y.nunique())

print("\nA3 features:")

for feature in features:
    print("-", feature)

# ============================================================
# 6. BASIC ENGINEERED FEATURE CHECK
# ============================================================

print("\nPhysical feature summary:")

print(
    df[physical_features]
    .describe()
    .T
)

print("\nMissing values in A3 features:")
print(X.isnull().sum())

print(
    "\nInfinite values detected:",
    np.isinf(
        X.select_dtypes(include=np.number)
    ).sum().sum()
)

# ============================================================
# 7. SAME CROSS-VALIDATION AS A1 AND A2
# ============================================================

cv = StratifiedKFold(
    n_splits=10,
    shuffle=True,
    random_state=42
)

# ============================================================
# 8. SAME SCORING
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
# 9. SAME MODELS AS A1 AND A2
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
# 10. MODEL EVALUATION
# ============================================================

results = []

print(
    "\nRunning 10-fold stratified cross-validation..."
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

        "Accuracy_Mean":
            accuracy_mean,

        "Accuracy_SD":
            accuracy_sd,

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
# 11. A3 RESULTS
# ============================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro_F1_Mean",
    ascending=False
)

a3_file = (
        OUTPUT_DIR
        / "A3_physical_features_results.csv"
)

results_df.to_csv(
    a3_file,
    index=False
)

print("\n" + "=" * 75)
print("A3 RESULTS")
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
# 12. COMPARE A1, A2 AND A3
# ============================================================

a1_file = (
        OUTPUT_DIR
        / "A1_raw_gas_baseline_results.csv"
)

a2_file = (
        OUTPUT_DIR
        / "A2_raw_plus_ratios_results.csv"
)

if a1_file.exists() and a2_file.exists():

    a1 = pd.read_csv(a1_file)
    a2 = pd.read_csv(a2_file)

    a1 = a1[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    a1.columns = [
        "Model",
        "A1_Macro_F1",
        "A1_SD"
    ]

    a2 = a2[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    a2.columns = [
        "Model",
        "A2_Macro_F1",
        "A2_SD"
    ]

    a3 = results_df[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    a3.columns = [
        "Model",
        "A3_Macro_F1",
        "A3_SD"
    ]

    comparison = (
        a1
        .merge(
            a2,
            on="Model"
        )
        .merge(
            a3,
            on="Model"
        )
    )

    comparison[
        "A2_minus_A1"
    ] = (
            comparison["A2_Macro_F1"]
            - comparison["A1_Macro_F1"]
    )

    comparison[
        "A3_minus_A2"
    ] = (
            comparison["A3_Macro_F1"]
            - comparison["A2_Macro_F1"]
    )

    comparison[
        "A3_minus_A1"
    ] = (
            comparison["A3_Macro_F1"]
            - comparison["A1_Macro_F1"]
    )

    comparison = comparison.sort_values(
        by="A3_Macro_F1",
        ascending=False
    )

    comparison_file = (
            OUTPUT_DIR
            / "A1_A2_A3_comparison.csv"
    )

    comparison.to_csv(
        comparison_file,
        index=False
    )

    print("\n" + "=" * 75)
    print("A1 VS A2 VS A3")
    print("=" * 75)

    print(
        comparison
        .round(4)
        .to_string(index=False)
    )

    print("\nComparison saved:")
    print(comparison_file)

# ============================================================
# 13. SAVE ENGINEERED FEATURE DEFINITIONS
# ============================================================

feature_definitions = pd.DataFrame({

    "Feature": [
        "Total_5Gas",
        "H2_share",
        "CH4_share",
        "C2H6_share",
        "C2H4_share",
        "C2H2_share"
    ],

    "Definition": [
        "H2 + CH4 + C2H6 + C2H4 + C2H2",
        "H2 / Total_5Gas",
        "CH4 / Total_5Gas",
        "C2H6 / Total_5Gas",
        "C2H4 / Total_5Gas",
        "C2H2 / Total_5Gas"
    ],

    "Interpretation": [
        "Total concentration of the five gases available in the dataset",
        "Relative hydrogen contribution",
        "Relative methane contribution",
        "Relative ethane contribution",
        "Relative ethylene contribution",
        "Relative acetylene contribution"
    ]
})

definitions_file = (
        OUTPUT_DIR
        / "A3_physical_feature_definitions.csv"
)

feature_definitions.to_csv(
    definitions_file,
    index=False
)

print("\nSaved A3 results:")
print(a3_file)

print("\nSaved feature definitions:")
print(definitions_file)

print("\n" + "=" * 75)
print("A3 EXPERIMENT COMPLETED")
print("=" * 75)