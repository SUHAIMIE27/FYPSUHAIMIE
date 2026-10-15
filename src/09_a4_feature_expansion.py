from pathlib import Path
from itertools import combinations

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
# 2. LOAD ORIGINAL DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 75)
print("DGA FYP - A4 MATHEMATICAL FEATURE EXPANSION")
print("=" * 75)

# ============================================================
# 3. RECREATE A3 PHYSICAL FEATURES
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

# We use Total_5Gas instead of TDCG because CO is unavailable.
df["Total_5Gas"] = df[gas_columns].sum(axis=1)

safe_total = df["Total_5Gas"].replace(0, np.nan)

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
# 4. A3 BASE FEATURES
# ============================================================

base_features = [
    # Raw gases
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm",

    # Existing DGA ratios
    "Ratio_CH4_H2",
    "Ratio_C2H2_C2H4",
    "Ratio_C2H4_C2H6",

    # Physical A3 features
    "Total_5Gas",
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]

# ============================================================
# 5. SAFE DIVISION FUNCTION
# ============================================================

def safe_divide(numerator, denominator, epsilon=1e-8):

    result = np.zeros_like(
        numerator,
        dtype=float
    )

    valid = np.abs(denominator) > epsilon

    np.divide(
        numerator,
        denominator,
        out=result,
        where=valid
    )

    return result


# ============================================================
# 6. FEATURE EXPANSION FUNCTION
# ============================================================

def expand_features(dataframe, features):

    # Start by retaining all original A3 features.
    generated = {
        feature: dataframe[feature].to_numpy(dtype=float)
        for feature in features
    }

    # Every unique pair of features
    for feature_a, feature_b in combinations(features, 2):

        a = dataframe[feature_a].to_numpy(dtype=float)
        b = dataframe[feature_b].to_numpy(dtype=float)

        # Addition
        generated[
            f"{feature_a}__PLUS__{feature_b}"
        ] = a + b

        # Directed subtraction
        generated[
            f"{feature_a}__MINUS__{feature_b}"
        ] = a - b

        generated[
            f"{feature_b}__MINUS__{feature_a}"
        ] = b - a

        # Absolute difference
        generated[
            f"{feature_a}__ABSDIFF__{feature_b}"
        ] = np.abs(a - b)

        # Safe ratios
        generated[
            f"{feature_a}__DIV__{feature_b}"
        ] = safe_divide(a, b)

        generated[
            f"{feature_b}__DIV__{feature_a}"
        ] = safe_divide(b, a)

        # Interaction/product
        generated[
            f"{feature_a}__MUL__{feature_b}"
        ] = a * b

    expanded_df = pd.DataFrame(
        generated,
        index=dataframe.index
    )

    expanded_df = (
        expanded_df
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0)
    )

    return expanded_df


# ============================================================
# 7. GENERATE A4 REPRESENTATION
# ============================================================

X = expand_features(
    df,
    base_features
)

y = df["Fault_Class"]

number_pairs = (
        len(base_features)
        * (len(base_features) - 1)
        // 2
)

expected_features = (
        len(base_features)
        + number_pairs * 7
)

print("\nA3 base features       :", len(base_features))
print("Unique feature pairs  :", number_pairs)
print("Expected A4 features  :", expected_features)
print("Actual A4 features    :", X.shape[1])
print("Samples               :", X.shape[0])

# ============================================================
# 8. VALIDITY CHECK
# ============================================================

missing_count = X.isnull().sum().sum()

infinite_count = np.isinf(
    X.to_numpy(dtype=float)
).sum()

print("\nMissing values :", missing_count)
print("Infinite values:", infinite_count)

if missing_count != 0:
    raise ValueError(
        "A4 contains missing values."
    )

if infinite_count != 0:
    raise ValueError(
        "A4 contains infinite values."
    )

print("\nA4 representation passed validity checks.")

# ============================================================
# 9. CROSS-VALIDATION
# ============================================================

cv = StratifiedKFold(
    n_splits=10,
    shuffle=True,
    random_state=42
)

# ============================================================
# 10. SCORING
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
# 11. SAME MODELS AS A1-A3
# ============================================================

models = {

    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        n_jobs=-1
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
# 12. EVALUATE MODELS
# ============================================================

results = []

print(
    "\nRunning A4 10-fold stratified cross-validation..."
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
# 13. SAVE A4 RESULTS
# ============================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro_F1_Mean",
    ascending=False
)

a4_file = (
        OUTPUT_DIR
        / "A4_expanded_features_results.csv"
)

results_df.to_csv(
    a4_file,
    index=False
)

print("\n" + "=" * 75)
print("A4 RESULTS")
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
# 14. SAVE FEATURE NAMES / LINEAGE
# ============================================================

feature_names_file = (
        OUTPUT_DIR
        / "A4_feature_names.csv"
)

pd.DataFrame({
    "Feature": X.columns
}).to_csv(
    feature_names_file,
    index=False
)

# ============================================================
# 15. COMPARE A1-A4
# ============================================================

previous_files = {
    "A1": OUTPUT_DIR / "A1_raw_gas_baseline_results.csv",
    "A2": OUTPUT_DIR / "A2_raw_plus_ratios_results.csv",
    "A3": OUTPUT_DIR / "A3_physical_features_results.csv"
}

if all(path.exists() for path in previous_files.values()):

    comparison = None

    for stage, path in previous_files.items():

        stage_df = pd.read_csv(path)[
            [
                "Model",
                "Macro_F1_Mean",
                "Macro_F1_SD"
            ]
        ].copy()

        stage_df.columns = [
            "Model",
            f"{stage}_Macro_F1",
            f"{stage}_SD"
        ]

        if comparison is None:
            comparison = stage_df
        else:
            comparison = comparison.merge(
                stage_df,
                on="Model"
            )

    a4_compare = results_df[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    a4_compare.columns = [
        "Model",
        "A4_Macro_F1",
        "A4_SD"
    ]

    comparison = comparison.merge(
        a4_compare,
        on="Model"
    )

    comparison["A4_minus_A3"] = (
            comparison["A4_Macro_F1"]
            - comparison["A3_Macro_F1"]
    )

    comparison["A4_minus_A1"] = (
            comparison["A4_Macro_F1"]
            - comparison["A1_Macro_F1"]
    )

    comparison = comparison.sort_values(
        by="A4_Macro_F1",
        ascending=False
    )

    comparison_file = (
            OUTPUT_DIR
            / "A1_A2_A3_A4_comparison.csv"
    )

    comparison.to_csv(
        comparison_file,
        index=False
    )

    print("\n" + "=" * 75)
    print("A1 VS A2 VS A3 VS A4")
    print("=" * 75)

    print(
        comparison
        .round(4)
        .to_string(index=False)
    )

    print("\nComparison saved:")
    print(comparison_file)

print("\nA4 results saved:")
print(a4_file)

print("\nFeature names saved:")
print(feature_names_file)

print("\n" + "=" * 75)
print("A4 FEATURE EXPANSION COMPLETED")
print("=" * 75)