from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import binomtest

from sklearn.metrics import (
    accuracy_score,
    f1_score
)


# ============================================================
# CONFIGURATION
# ============================================================

ALPHA = 0.05


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs"


RF_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_OOF_predictions.csv"
)

DUVAL_FILE = (
        OUTPUT_DIR
        / "Duval_Triangle1_predictions.csv"
)

ROGERS_FILE = (
        OUTPUT_DIR
        / "Rogers_Ratio_predictions.csv"
)

IEC_FILE = (
        OUTPUT_DIR
        / "IEC60599_predictions.csv"
)


SUMMARY_FILE = (
        OUTPUT_DIR
        / "Conventional_vs_RF_summary.csv"
)

STATISTICS_FILE = (
        OUTPUT_DIR
        / "Conventional_vs_RF_McNemar.csv"
)


# ============================================================
# HOLM CORRECTION
# ============================================================

def holm_adjust(p_values):

    p_values = np.asarray(
        p_values,
        dtype=float
    )

    n = len(p_values)

    order = np.argsort(
        p_values
    )

    adjusted = np.empty(
        n,
        dtype=float
    )

    running_max = 0.0

    for rank, index in enumerate(order):

        corrected = (
                p_values[index]
                * (n - rank)
        )

        corrected = min(
            corrected,
            1.0
        )

        running_max = max(
            running_max,
            corrected
        )

        adjusted[index] = (
            running_max
        )

    return adjusted


# ============================================================
# EXACT MCNEMAR TEST
# ============================================================

def exact_mcnemar(
        true_labels,
        conventional_predictions,
        rf_predictions
):

    true_labels = np.asarray(
        true_labels
    )

    conventional_predictions = np.asarray(
        conventional_predictions
    )

    rf_predictions = np.asarray(
        rf_predictions
    )


    conventional_correct = (
            conventional_predictions
            == true_labels
    )

    rf_correct = (
            rf_predictions
            == true_labels
    )


    both_correct = int(
        np.sum(
            conventional_correct
            & rf_correct
        )
    )


    both_wrong = int(
        np.sum(
            ~conventional_correct
            & ~rf_correct
        )
    )


    # RF correct, conventional wrong
    rf_only_correct = int(
        np.sum(
            ~conventional_correct
            & rf_correct
        )
    )


    # Conventional correct, RF wrong
    conventional_only_correct = int(
        np.sum(
            conventional_correct
            & ~rf_correct
        )
    )


    discordant = (
            rf_only_correct
            + conventional_only_correct
    )


    if discordant == 0:

        p_value = 1.0

    else:

        result = binomtest(
            k=min(
                rf_only_correct,
                conventional_only_correct
            ),
            n=discordant,
            p=0.5,
            alternative="two-sided"
        )

        p_value = float(
            result.pvalue
        )


    return {

        "Both_Correct":
            both_correct,

        "Both_Wrong":
            both_wrong,

        "RF_Correct_Conventional_Wrong":
            rf_only_correct,

        "Conventional_Correct_RF_Wrong":
            conventional_only_correct,

        "Discordant_Pairs":
            discordant,

        "McNemar_Exact_p":
            p_value
    }


# ============================================================
# CLASS COLLAPSE FOR ROGERS
# ============================================================

def rogers_class(value):

    if value in {
        "D1",
        "D2"
    }:

        return "Discharge"

    return value


# ============================================================
# LOAD FILES
# ============================================================

print(
    "=" * 80
)

print(
    "DGA FYP - CONVENTIONAL METHODS VS RF"
)

print(
    "PAIRED STATISTICAL COMPARISON"
)

print(
    "=" * 80
)


for path in [
    RF_FILE,
    DUVAL_FILE,
    ROGERS_FILE,
    IEC_FILE
]:

    if not path.exists():

        raise FileNotFoundError(
            f"Missing required file:\n{path}"
        )


rf_df = pd.read_csv(
    RF_FILE
)

duval_df = pd.read_csv(
    DUVAL_FILE
)

rogers_df = pd.read_csv(
    ROGERS_FILE
)

iec_df = pd.read_csv(
    IEC_FILE
)


# ============================================================
# RESULT STORAGE
# ============================================================

summary_rows = []

statistical_rows = []


# ============================================================
# 1. DUVAL TRIANGLE 1
# ============================================================

fault_classes = [
    "PD",
    "D1",
    "D2",
    "T1",
    "T2",
    "T3"
]


duval_merged = (
    duval_df
    .merge(

        rf_df[
            [
                "Sample_ID",
                "True_Class",
                "Predicted_Class"
            ]
        ],

        on="Sample_ID",
        how="inner"
    )
)


duval_eval = (
    duval_merged[
        (
            duval_merged[
                "Reference_Class"
            ]
            .isin(
                fault_classes
            )
        )
        &
        (
            duval_merged[
                "Duval_Prediction"
            ]
            .isin(
                fault_classes
            )
        )
        ]
    .copy()
)


duval_true = (
    duval_eval[
        "Reference_Class"
    ]
)

duval_pred = (
    duval_eval[
        "Duval_Prediction"
    ]
)

duval_rf = (
    duval_eval[
        "Predicted_Class"
    ]
)


duval_accuracy = accuracy_score(
    duval_true,
    duval_pred
)

duval_rf_accuracy = accuracy_score(
    duval_true,
    duval_rf
)


duval_f1 = f1_score(
    duval_true,
    duval_pred,
    labels=fault_classes,
    average="macro",
    zero_division=0
)

duval_rf_f1 = f1_score(
    duval_true,
    duval_rf,
    labels=fault_classes,
    average="macro",
    zero_division=0
)


summary_rows.append({

    "Method":
        "Duval Triangle 1",

    "N_Same_Cases":
        len(
            duval_eval
        ),

    "Conventional_Accuracy":
        duval_accuracy,

    "RF_Accuracy":
        duval_rf_accuracy,

    "Accuracy_Difference_RF_minus_Conventional":
        duval_rf_accuracy
        - duval_accuracy,

    "Conventional_Macro_F1":
        duval_f1,

    "RF_Macro_F1":
        duval_rf_f1,

    "Macro_F1_Difference_RF_minus_Conventional":
        duval_rf_f1
        - duval_f1
})


duval_stats = exact_mcnemar(
    duval_true,
    duval_pred,
    duval_rf
)


duval_stats[
    "Method"
] = "Duval Triangle 1"

duval_stats[
    "N"
] = len(
    duval_eval
)

statistical_rows.append(
    duval_stats
)


# ============================================================
# 2. IEC 60599
# ============================================================

iec_merged = (
    iec_df
    .merge(

        rf_df[
            [
                "Sample_ID",
                "True_Class",
                "Predicted_Class"
            ]
        ],

        on="Sample_ID",
        how="inner"
    )
)


iec_eval = (
    iec_merged[
        (
            iec_merged[
                "Reference_Class"
            ]
            .isin(
                fault_classes
            )
        )
        &
        (
            iec_merged[
                "IEC60599_Prediction"
            ]
            .isin(
                fault_classes
            )
        )
        ]
    .copy()
)


iec_true = (
    iec_eval[
        "Reference_Class"
    ]
)

iec_pred = (
    iec_eval[
        "IEC60599_Prediction"
    ]
)

iec_rf = (
    iec_eval[
        "Predicted_Class"
    ]
)


iec_accuracy = accuracy_score(
    iec_true,
    iec_pred
)

iec_rf_accuracy = accuracy_score(
    iec_true,
    iec_rf
)


iec_f1 = f1_score(
    iec_true,
    iec_pred,
    labels=fault_classes,
    average="macro",
    zero_division=0
)

iec_rf_f1 = f1_score(
    iec_true,
    iec_rf,
    labels=fault_classes,
    average="macro",
    zero_division=0
)


summary_rows.append({

    "Method":
        "IEC 60599",

    "N_Same_Cases":
        len(
            iec_eval
        ),

    "Conventional_Accuracy":
        iec_accuracy,

    "RF_Accuracy":
        iec_rf_accuracy,

    "Accuracy_Difference_RF_minus_Conventional":
        iec_rf_accuracy
        - iec_accuracy,

    "Conventional_Macro_F1":
        iec_f1,

    "RF_Macro_F1":
        iec_rf_f1,

    "Macro_F1_Difference_RF_minus_Conventional":
        iec_rf_f1
        - iec_f1
})


iec_stats = exact_mcnemar(
    iec_true,
    iec_pred,
    iec_rf
)


iec_stats[
    "Method"
] = "IEC 60599"

iec_stats[
    "N"
] = len(
    iec_eval
)

statistical_rows.append(
    iec_stats
)


# ============================================================
# 3. ROGERS RATIO
# ============================================================

rogers_merged = (
    rogers_df
    .merge(

        rf_df[
            [
                "Sample_ID",
                "True_Class",
                "Predicted_Class"
            ]
        ],

        on="Sample_ID",
        how="inner"
    )
)


rogers_classes = [
    "Normal",
    "PD",
    "Discharge",
    "T1",
    "T2",
    "T3"
]


rogers_merged[
    "RF_Class"
] = (
    rogers_merged[
        "Predicted_Class"
    ]
    .apply(
        rogers_class
    )
)


rogers_eval = (
    rogers_merged[
        rogers_merged[
            "Rogers_Prediction"
        ]
        .isin(
            rogers_classes
        )
    ]
        .copy()
)


rogers_true = (
    rogers_eval[
        "Reference_Class_Rogers"
    ]
)

rogers_pred = (
    rogers_eval[
        "Rogers_Prediction"
    ]
)

rogers_rf = (
    rogers_eval[
        "RF_Class"
    ]
)


rogers_accuracy = accuracy_score(
    rogers_true,
    rogers_pred
)

rogers_rf_accuracy = accuracy_score(
    rogers_true,
    rogers_rf
)


rogers_f1 = f1_score(
    rogers_true,
    rogers_pred,
    labels=rogers_classes,
    average="macro",
    zero_division=0
)

rogers_rf_f1 = f1_score(
    rogers_true,
    rogers_rf,
    labels=rogers_classes,
    average="macro",
    zero_division=0
)


summary_rows.append({

    "Method":
        "Rogers Ratio Method",

    "N_Same_Cases":
        len(
            rogers_eval
        ),

    "Conventional_Accuracy":
        rogers_accuracy,

    "RF_Accuracy":
        rogers_rf_accuracy,

    "Accuracy_Difference_RF_minus_Conventional":
        rogers_rf_accuracy
        - rogers_accuracy,

    "Conventional_Macro_F1":
        rogers_f1,

    "RF_Macro_F1":
        rogers_rf_f1,

    "Macro_F1_Difference_RF_minus_Conventional":
        rogers_rf_f1
        - rogers_f1
})


rogers_stats = exact_mcnemar(
    rogers_true,
    rogers_pred,
    rogers_rf
)


rogers_stats[
    "Method"
] = "Rogers Ratio Method"

rogers_stats[
    "N"
] = len(
    rogers_eval
)

statistical_rows.append(
    rogers_stats
)


# ============================================================
# CREATE TABLES
# ============================================================

summary_df = pd.DataFrame(
    summary_rows
)


statistics_df = pd.DataFrame(
    statistical_rows
)


# ============================================================
# HOLM CORRECTION
# ============================================================

statistics_df[
    "McNemar_p_Holm"
] = holm_adjust(

    statistics_df[
        "McNemar_Exact_p"
    ]
    .to_numpy()
)


statistics_df[
    "Significant_After_Holm"
] = (

        statistics_df[
            "McNemar_p_Holm"
        ]
        < ALPHA
)


# ============================================================
# ORDER COLUMNS
# ============================================================

statistics_df = statistics_df[

    [
        "Method",
        "N",

        "Both_Correct",
        "Both_Wrong",

        "RF_Correct_Conventional_Wrong",
        "Conventional_Correct_RF_Wrong",

        "Discordant_Pairs",

        "McNemar_Exact_p",
        "McNemar_p_Holm",
        "Significant_After_Holm"
    ]
]


# ============================================================
# PRINT SUMMARY
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "SAME-CASE PERFORMANCE COMPARISON"
)

print(
    "=" * 80
)


print(
    summary_df
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT MCNEMAR
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "EXACT MCNEMAR TEST"
)

print(
    "=" * 80
)


print(
    statistics_df
    .to_string(
        index=False
    )
)


# ============================================================
# INTERPRETATION
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "INTERPRETATION GUIDE"
)

print(
    "=" * 80
)


print(
    "McNemar compares paired classification "
    "correctness on the exact same samples."
)

print(
    "RF_Correct_Conventional_Wrong > "
    "Conventional_Correct_RF_Wrong means "
    "RF wins more discordant cases."
)

print(
    "Holm-adjusted p < 0.05 indicates a "
    "significant paired accuracy difference."
)

print(
    "McNemar tests accuracy/correctness, "
    "NOT Macro-F1 directly."
)


# ============================================================
# SAVE
# ============================================================

summary_df.to_csv(
    SUMMARY_FILE,
    index=False
)


statistics_df.to_csv(
    STATISTICS_FILE,
    index=False
)


print(
    "\nSaved:"
)

print(
    SUMMARY_FILE
)

print(
    STATISTICS_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "CONVENTIONAL STATISTICAL COMPARISON COMPLETED"
)

print(
    "=" * 80
)