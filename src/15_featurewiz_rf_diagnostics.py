from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ============================================================
# CONFIGURATION
# ============================================================

N_SPLITS = 10
RANDOM_STATE = 42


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

FEATURES_BY_FOLD_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_features_by_fold.csv"
)

OOF_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_OOF_predictions.csv"
)

CLASS_REPORT_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_classification_report.csv"
)

CONFUSION_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_confusion_matrix.csv"
)

FOLD_DIAGNOSTICS_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_diagnostic_fold_results.csv"
)

CONFIDENCE_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_confidence_summary.csv"
)


# ============================================================
# SAFE DIVISION
# ============================================================

def safe_divide(
        numerator,
        denominator,
        epsilon=1e-8
):

    result = np.zeros_like(
        numerator,
        dtype=float
    )

    valid = (
            np.abs(denominator)
            > epsilon
    )

    np.divide(
        numerator,
        denominator,
        out=result,
        where=valid
    )

    return result


# ============================================================
# A4 FEATURE EXPANSION
# ============================================================

def expand_features(
        dataframe,
        features
):

    generated = {
        feature:
            dataframe[feature]
            .to_numpy(dtype=float)

        for feature
        in features
    }

    for (
            feature_a,
            feature_b
    ) in combinations(
        features,
        2
    ):

        a = dataframe[
            feature_a
        ].to_numpy(dtype=float)

        b = dataframe[
            feature_b
        ].to_numpy(dtype=float)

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
        .replace(
            [np.inf, -np.inf],
            np.nan
        )
        .fillna(0)
    )

    return expanded


# ============================================================
# LOAD DATA
# ============================================================

print("=" * 80)
print("A5 FEATUREWIZ + RANDOM FOREST OOF DIAGNOSTICS")
print("=" * 80)

df = pd.read_csv(
    DATA_PATH
)


# ============================================================
# A3 FEATURES
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

# Dataset does not contain CO.
# Total_5Gas is therefore NOT standard TDCG.
df["Total_5Gas"] = (
    df[gas_columns]
    .sum(axis=1)
)

safe_total = (
    df["Total_5Gas"]
    .replace(0, np.nan)
)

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

share_columns = [
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]

df[share_columns] = (
    df[share_columns]
    .replace(
        [np.inf, -np.inf],
        np.nan
    )
    .fillna(0)
)


# ============================================================
# A3 BASE FEATURE LIST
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
# CREATE A4
# ============================================================

X = expand_features(
    df,
    base_features
)

print(
    "\nSamples     :",
    X.shape[0]
)

print(
    "A4 features :",
    X.shape[1]
)

if X.shape[1] != 651:

    raise ValueError(
        f"Expected 651 features, "
        f"found {X.shape[1]}."
    )


# ============================================================
# TARGET
# ============================================================

label_encoder = LabelEncoder()

y = pd.Series(
    label_encoder.fit_transform(
        df["Fault_Class"]
    ),
    index=df.index,
    name="Fault_Class"
)

class_names = list(
    label_encoder.classes_
)

print(
    "Classes     :",
    class_names
)


# ============================================================
# LOAD SAVED FEATUREWIZ SELECTIONS
# ============================================================

if not FEATURES_BY_FOLD_FILE.exists():

    raise FileNotFoundError(
        "Missing "
        "A5_FeatureWiz_features_by_fold.csv"
    )


selected_df = pd.read_csv(
    FEATURES_BY_FOLD_FILE
)


required_columns = {
    "Fold",
    "Feature"
}

if not required_columns.issubset(
        selected_df.columns
):

    raise ValueError(
        "A5_FeatureWiz_features_by_fold.csv "
        "must contain Fold and Feature columns."
    )


print(
    "\nLoaded FeatureWiz fold-specific "
    "selected features."
)


# ============================================================
# OUTER CV
# ============================================================

outer_cv = StratifiedKFold(
    n_splits=N_SPLITS,
    shuffle=True,
    random_state=RANDOM_STATE
)


# ============================================================
# OOF STORAGE
# ============================================================

oof_predictions = np.full(
    len(df),
    -1,
    dtype=int
)

oof_confidence = np.full(
    len(df),
    np.nan,
    dtype=float
)

oof_true_probability = np.full(
    len(df),
    np.nan,
    dtype=float
)

oof_correct = np.zeros(
    len(df),
    dtype=bool
)

fold_assignment = np.zeros(
    len(df),
    dtype=int
)

selected_count_per_sample = np.zeros(
    len(df),
    dtype=int
)

fold_results = []


# ============================================================
# OUTER LOOP
# ============================================================

for fold, (
        train_index,
        test_index
) in enumerate(
    outer_cv.split(X, y),
    start=1
):

    print(
        "\n" + "=" * 80
    )

    print(
        f"FOLD {fold}/{N_SPLITS}"
    )

    print(
        "=" * 80
    )


    # ========================================================
    # GET SAVED FEATUREWIZ FEATURES FOR THIS FOLD
    # ========================================================

    selected_features = (
        selected_df[
            selected_df["Fold"]
            == fold
            ]["Feature"]
        .tolist()
    )


    if len(selected_features) == 0:

        raise ValueError(
            f"No saved FeatureWiz features "
            f"found for fold {fold}."
        )


    missing_features = [

        feature

        for feature
        in selected_features

        if feature
           not in X.columns
    ]


    if missing_features:

        raise ValueError(
            f"Fold {fold} contains feature names "
            f"not present in A4: "
            f"{missing_features[:10]}"
        )


    print(
        "Selected features:",
        len(selected_features)
    )


    # ========================================================
    # DATA
    # ========================================================

    X_train = (
        X.iloc[
            train_index
        ][selected_features]
        .copy()
    )

    X_test = (
        X.iloc[
            test_index
        ][selected_features]
        .copy()
    )

    y_train = (
        y.iloc[
            train_index
        ]
        .copy()
    )

    y_test = (
        y.iloc[
            test_index
        ]
        .copy()
    )


    # ========================================================
    # RANDOM FOREST
    # ========================================================

    rf = RandomForestClassifier(
        n_estimators=300,
        random_state=RANDOM_STATE,
        n_jobs=-1
    )


    rf.fit(
        X_train,
        y_train
    )


    predictions = rf.predict(
        X_test
    )


    probabilities = rf.predict_proba(
        X_test
    )


    confidence = np.max(
        probabilities,
        axis=1
    )


    true_probability = (
        probabilities[
            np.arange(
                len(y_test)
            ),
            y_test.to_numpy()
        ]
    )


    # ========================================================
    # STORE OOF PREDICTIONS
    # ========================================================

    oof_predictions[
        test_index
    ] = predictions

    oof_confidence[
        test_index
    ] = confidence

    oof_true_probability[
        test_index
    ] = true_probability

    oof_correct[
        test_index
    ] = (
            predictions
            == y_test.to_numpy()
    )

    fold_assignment[
        test_index
    ] = fold

    selected_count_per_sample[
        test_index
    ] = len(
        selected_features
    )


    # ========================================================
    # FOLD METRICS
    # ========================================================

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


    print(
        f"Accuracy : {accuracy:.4f}"
    )

    print(
        f"Macro F1 : {macro_f1:.4f}"
    )


    fold_results.append({

        "Fold":
            fold,

        "Selected_Features":
            len(
                selected_features
            ),

        "Accuracy":
            accuracy,

        "Macro_Precision":
            macro_precision,

        "Macro_Recall":
            macro_recall,

        "Macro_F1":
            macro_f1
    })


# ============================================================
# VALIDATE OOF COVERAGE
# ============================================================

if np.any(
        oof_predictions < 0
):

    raise ValueError(
        "Some samples did not receive "
        "an OOF prediction."
    )


# ============================================================
# OVERALL OOF METRICS
# ============================================================

overall_accuracy = accuracy_score(
    y,
    oof_predictions
)

overall_macro_precision = precision_score(
    y,
    oof_predictions,
    average="macro",
    zero_division=0
)

overall_macro_recall = recall_score(
    y,
    oof_predictions,
    average="macro",
    zero_division=0
)

overall_macro_f1 = f1_score(
    y,
    oof_predictions,
    average="macro",
    zero_division=0
)


print(
    "\n" + "=" * 80
)

print(
    "POOLED OUT-OF-FOLD PERFORMANCE"
)

print(
    "=" * 80
)

print(
    f"Accuracy        : "
    f"{overall_accuracy:.4f}"
)

print(
    f"Macro Precision : "
    f"{overall_macro_precision:.4f}"
)

print(
    f"Macro Recall    : "
    f"{overall_macro_recall:.4f}"
)

print(
    f"Macro F1        : "
    f"{overall_macro_f1:.4f}"
)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

report = classification_report(
    y,
    oof_predictions,
    target_names=class_names,
    output_dict=True,
    zero_division=0
)

report_df = (
    pd.DataFrame(
        report
    )
    .transpose()
)


print(
    "\n" + "=" * 80
)

print(
    "PER-CLASS PERFORMANCE"
)

print(
    "=" * 80
)

print(
    report_df
    .round(4)
    .to_string()
)


# ============================================================
# CONFUSION MATRIX
# ============================================================

cm = confusion_matrix(
    y,
    oof_predictions
)

cm_df = pd.DataFrame(
    cm,
    index=class_names,
    columns=class_names
)

cm_df.index.name = (
    "Actual"
)

cm_df.columns.name = (
    "Predicted"
)


print(
    "\n" + "=" * 80
)

print(
    "CONFUSION MATRIX"
)

print(
    "=" * 80
)

print(
    cm_df.to_string()
)


# ============================================================
# CREATE OOF DATAFRAME
# ============================================================

predicted_labels = (
    label_encoder.inverse_transform(
        oof_predictions
    )
)

true_labels = (
    label_encoder.inverse_transform(
        y.to_numpy()
    )
)


oof_df = pd.DataFrame({

    "Row_Index":
        np.arange(
            len(df)
        ),

    "Sample_ID":
        df["Sample_ID"].to_numpy(),

    "Fold":
        fold_assignment,

    "True_Class":
        true_labels,

    "Predicted_Class":
        predicted_labels,

    "Correct":
        oof_correct,

    "Prediction_Confidence":
        oof_confidence,

    "True_Class_Probability":
        oof_true_probability,

    "Selected_Features_In_Fold":
        selected_count_per_sample
})


# ============================================================
# CONFIDENCE SUMMARY
# ============================================================

correct_confidence = (
    oof_df.loc[
        oof_df["Correct"],
        "Prediction_Confidence"
    ]
)

wrong_confidence = (
    oof_df.loc[
        ~oof_df["Correct"],
        "Prediction_Confidence"
    ]
)


confidence_summary_df = pd.DataFrame([

    {
        "Group":
            "All",

        "N":
            len(oof_df),

        "Mean_Confidence":
            oof_df[
                "Prediction_Confidence"
            ].mean(),

        "Median_Confidence":
            oof_df[
                "Prediction_Confidence"
            ].median()
    },

    {
        "Group":
            "Correct",

        "N":
            len(
                correct_confidence
            ),

        "Mean_Confidence":
            correct_confidence.mean(),

        "Median_Confidence":
            correct_confidence.median()
    },

    {
        "Group":
            "Incorrect",

        "N":
            len(
                wrong_confidence
            ),

        "Mean_Confidence":
            wrong_confidence.mean(),

        "Median_Confidence":
            wrong_confidence.median()
    }

])


print(
    "\n" + "=" * 80
)

print(
    "PREDICTION CONFIDENCE"
)

print(
    "=" * 80
)

print(
    confidence_summary_df
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# HIGHEST-CONFIDENCE ERRORS
# ============================================================

errors_df = (
    oof_df[
        ~oof_df["Correct"]
    ]
    .sort_values(
        by="Prediction_Confidence",
        ascending=False
    )
)


print(
    "\n" + "=" * 80
)

print(
    "TOP 15 HIGH-CONFIDENCE ERRORS"
)

print(
    "=" * 80
)

print(
    errors_df[
        [
            "Sample_ID",
            "Fold",
            "True_Class",
            "Predicted_Class",
            "Prediction_Confidence",
            "True_Class_Probability"
        ]
    ]
    .head(15)
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# SAVE FILES
# ============================================================

oof_df.to_csv(
    OOF_FILE,
    index=False
)

report_df.to_csv(
    CLASS_REPORT_FILE
)

cm_df.to_csv(
    CONFUSION_FILE
)

pd.DataFrame(
    fold_results
).to_csv(
    FOLD_DIAGNOSTICS_FILE,
    index=False
)

confidence_summary_df.to_csv(
    CONFIDENCE_FILE,
    index=False
)


print(
    "\nSaved:"
)

print(
    OOF_FILE
)

print(
    CLASS_REPORT_FILE
)

print(
    CONFUSION_FILE
)

print(
    FOLD_DIAGNOSTICS_FILE
)

print(
    CONFIDENCE_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "FEATUREWIZ + RF DIAGNOSTICS COMPLETED"
)

print(
    "=" * 80
)