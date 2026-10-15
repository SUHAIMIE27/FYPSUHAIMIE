from pathlib import Path
from itertools import combinations
from collections import Counter

import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.pipeline import Pipeline

from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

from featurewiz import FeatureWiz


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
# SAFE DIVISION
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
# MATHEMATICAL FEATURE EXPANSION
# ============================================================

def expand_features(dataframe, features):

    generated = {
        feature: dataframe[feature].to_numpy(dtype=float)
        for feature in features
    }

    for feature_a, feature_b in combinations(features, 2):

        a = dataframe[feature_a].to_numpy(dtype=float)
        b = dataframe[feature_b].to_numpy(dtype=float)

        generated[
            f"{feature_a}__PLUS__{feature_b}"
        ] = a + b

        generated[
            f"{feature_a}__MINUS__{feature_b}"
        ] = a - b

        generated[
            f"{feature_b}__MINUS__{feature_a}"
        ] = b - a

        generated[
            f"{feature_a}__ABSDIFF__{feature_b}"
        ] = np.abs(a - b)

        generated[
            f"{feature_a}__DIV__{feature_b}"
        ] = safe_divide(a, b)

        generated[
            f"{feature_b}__DIV__{feature_a}"
        ] = safe_divide(b, a)

        generated[
            f"{feature_a}__MUL__{feature_b}"
        ] = a * b

    expanded = pd.DataFrame(
        generated,
        index=dataframe.index
    )

    expanded = (
        expanded
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0)
    )

    return expanded


# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 80)
print("DGA FYP - A5 FEATUREWIZ NESTED CROSS-VALIDATION")
print("=" * 80)


# ============================================================
# RECREATE A3 PHYSICAL FEATURES
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

# CO is unavailable, therefore this is Total_5Gas,
# not standard TDCG.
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
# A3 BASE FEATURES
# ============================================================

base_features = [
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


# ============================================================
# GENERATE A4 REPRESENTATION
# ============================================================

X = expand_features(
    df,
    base_features
)

label_encoder = LabelEncoder()

y = pd.Series(
    label_encoder.fit_transform(
        df["Fault_Class"]
    ),
    index=df.index,
    name="Fault_Class"
)

print("\nSamples          :", X.shape[0])
print("A4 features      :", X.shape[1])
print("Number of classes:", len(label_encoder.classes_))
print("Classes          :", list(label_encoder.classes_))


# ============================================================
# OUTER CROSS-VALIDATION
# ============================================================

outer_cv = StratifiedKFold(
    n_splits=10,
    shuffle=True,
    random_state=42
)


# ============================================================
# MODEL FACTORY
# ============================================================

def create_models():

    return {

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
# STORAGE
# ============================================================

fold_results = []

feature_frequency = Counter()

fold_feature_records = []

selected_counts = []


# ============================================================
# RUN 10 OUTER FOLDS
# ============================================================

for fold_number, (train_index, test_index) in enumerate(
        outer_cv.split(X, y),
        start=1
):

    print("\n" + "=" * 80)
    print(f"OUTER FOLD {fold_number}/10")
    print("=" * 80)

    X_train = X.iloc[train_index].copy()
    X_test = X.iloc[test_index].copy()

    y_train = y.iloc[train_index].copy()
    y_test = y.iloc[test_index].copy()

    print("Training samples:", len(X_train))
    print("Test samples    :", len(X_test))

    # ========================================================
    # FEATUREWIZ FIT ON TRAINING FOLD ONLY
    # ========================================================

    print("\nRunning FeatureWiz on training fold...")

    wiz = FeatureWiz(
        feature_engg="",
        transform_target=False,
        verbose=0
    )

    X_train_selected, y_train_selected = wiz.fit_transform(
        X_train,
        y_train
    )

    # Test fold is transformed only.
    X_test_selected = wiz.transform(
        X_test
    )

    selected_features = list(wiz.features)

    selected_count = len(selected_features)

    selected_counts.append(
        selected_count
    )

    print(
        "Selected features:",
        selected_count
    )

    # ========================================================
    # FEATURE STABILITY RECORDING
    # ========================================================

    feature_frequency.update(
        selected_features
    )

    for feature in selected_features:

        fold_feature_records.append({
            "Fold": fold_number,
            "Feature": feature
        })

    # ========================================================
    # MODELS
    # ========================================================

    models = create_models()

    for model_name, model in models.items():

        print(
            f"  Evaluating {model_name}..."
        )

        model.fit(
            X_train_selected,
            y_train
        )

        predictions = model.predict(
            X_test_selected
        )

        accuracy = accuracy_score(
            y_test,
            predictions
        )

        macro_precision = precision_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0
        )

        macro_recall = recall_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0
        )

        macro_f1 = f1_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0
        )

        fold_results.append({
            "Fold": fold_number,
            "Model": model_name,
            "Selected_Features": selected_count,
            "Accuracy": accuracy,
            "Macro_Precision": macro_precision,
            "Macro_Recall": macro_recall,
            "Macro_F1": macro_f1
        })

        print(
            f"      Macro F1 = {macro_f1:.4f}"
        )


# ============================================================
# SAVE FOLD-LEVEL RESULTS
# ============================================================

fold_results_df = pd.DataFrame(
    fold_results
)

fold_results_file = (
        OUTPUT_DIR
        / "A5_FeatureWiz_fold_results.csv"
)

fold_results_df.to_csv(
    fold_results_file,
    index=False
)


# ============================================================
# SUMMARY RESULTS
# ============================================================

summary_rows = []

for model_name in fold_results_df["Model"].unique():

    model_data = fold_results_df[
        fold_results_df["Model"] == model_name
        ]

    summary_rows.append({

        "Model": model_name,

        "Accuracy_Mean":
            model_data["Accuracy"].mean(),

        "Accuracy_SD":
            model_data["Accuracy"].std(ddof=1),

        "Macro_Precision_Mean":
            model_data["Macro_Precision"].mean(),

        "Macro_Precision_SD":
            model_data["Macro_Precision"].std(ddof=1),

        "Macro_Recall_Mean":
            model_data["Macro_Recall"].mean(),

        "Macro_Recall_SD":
            model_data["Macro_Recall"].std(ddof=1),

        "Macro_F1_Mean":
            model_data["Macro_F1"].mean(),

        "Macro_F1_SD":
            model_data["Macro_F1"].std(ddof=1)
    })


summary_df = pd.DataFrame(
    summary_rows
)

summary_df = summary_df.sort_values(
    by="Macro_F1_Mean",
    ascending=False
)

summary_file = (
        OUTPUT_DIR
        / "A5_FeatureWiz_results.csv"
)

summary_df.to_csv(
    summary_file,
    index=False
)


# ============================================================
# FEATURE STABILITY
# ============================================================

feature_stability_df = pd.DataFrame(
    [
        {
            "Feature": feature,
            "Selected_Folds": count,
            "Selection_Frequency": count / 10
        }
        for feature, count
        in feature_frequency.items()
    ]
)

feature_stability_df = feature_stability_df.sort_values(
    by=[
        "Selected_Folds",
        "Feature"
    ],
    ascending=[
        False,
        True
    ]
)

stability_file = (
        OUTPUT_DIR
        / "A5_FeatureWiz_feature_stability.csv"
)

feature_stability_df.to_csv(
    stability_file,
    index=False
)


# ============================================================
# FEATURES SELECTED IN EACH FOLD
# ============================================================

fold_features_df = pd.DataFrame(
    fold_feature_records
)

fold_features_file = (
        OUTPUT_DIR
        / "A5_FeatureWiz_features_by_fold.csv"
)

fold_features_df.to_csv(
    fold_features_file,
    index=False
)


# ============================================================
# SELECTED FEATURE COUNT SUMMARY
# ============================================================

print("\n" + "=" * 80)
print("FEATUREWIZ SELECTION SUMMARY")
print("=" * 80)

print(
    "Selected features per fold:",
    selected_counts
)

print(
    f"Mean selected features: "
    f"{np.mean(selected_counts):.2f}"
)

print(
    f"SD selected features  : "
    f"{np.std(selected_counts, ddof=1):.2f}"
)

print(
    f"Minimum selected      : "
    f"{np.min(selected_counts)}"
)

print(
    f"Maximum selected      : "
    f"{np.max(selected_counts)}"
)


# ============================================================
# PRINT MODEL RESULTS
# ============================================================

print("\n" + "=" * 80)
print("A5 FEATUREWIZ RESULTS")
print("=" * 80)

print(
    summary_df[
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
# TOP STABLE FEATURES
# ============================================================

print("\n" + "=" * 80)
print("TOP STABLE FEATURES")
print("=" * 80)

print(
    feature_stability_df.head(30)
    .to_string(index=False)
)


# ============================================================
# COMPARE WITH A4
# ============================================================

a4_file = (
        OUTPUT_DIR
        / "A4_expanded_features_results.csv"
)

if a4_file.exists():

    a4_df = pd.read_csv(
        a4_file
    )

    comparison = a4_df[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    comparison.columns = [
        "Model",
        "A4_Macro_F1",
        "A4_SD"
    ]

    a5_compare = summary_df[
        [
            "Model",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ].copy()

    a5_compare.columns = [
        "Model",
        "A5_FeatureWiz_Macro_F1",
        "A5_FeatureWiz_SD"
    ]

    comparison = comparison.merge(
        a5_compare,
        on="Model"
    )

    comparison[
        "A5_minus_A4"
    ] = (
            comparison[
                "A5_FeatureWiz_Macro_F1"
            ]
            - comparison[
                "A4_Macro_F1"
            ]
    )

    comparison = comparison.sort_values(
        by="A5_FeatureWiz_Macro_F1",
        ascending=False
    )

    comparison_file = (
            OUTPUT_DIR
            / "A4_vs_A5_FeatureWiz.csv"
    )

    comparison.to_csv(
        comparison_file,
        index=False
    )

    print("\n" + "=" * 80)
    print("A4 VS A5 FEATUREWIZ")
    print("=" * 80)

    print(
        comparison
        .round(4)
        .to_string(index=False)
    )

    print("\nComparison saved:")
    print(comparison_file)


# ============================================================
# FILE LOCATIONS
# ============================================================

print("\nSaved:")
print(summary_file)
print(fold_results_file)
print(stability_file)
print(fold_features_file)

print("\n" + "=" * 80)
print("A5 FEATUREWIZ EXPERIMENT COMPLETED")
print("=" * 80)