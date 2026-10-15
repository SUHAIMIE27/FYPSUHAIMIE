from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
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

RF_OOF_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_OOF_predictions.csv"
)

IEC_PREDICTIONS_FILE = (
        OUTPUT_DIR
        / "IEC60599_predictions.csv"
)

IEC_SUMMARY_FILE = (
        OUTPUT_DIR
        / "IEC60599_summary.csv"
)

IEC_REPORT_FILE = (
        OUTPUT_DIR
        / "IEC60599_classification_report.csv"
)

IEC_CONFUSION_FILE = (
        OUTPUT_DIR
        / "IEC60599_confusion_matrix.csv"
)

IEC_RF_COMPARISON_FILE = (
        OUTPUT_DIR
        / "IEC60599_vs_FeatureWiz_RF.csv"
)


# ============================================================
# SAFE CONVENTIONAL RATIO
# ============================================================

def calculate_ratio(
        numerator,
        denominator
):
    """
    Conventional ratio handling.

    denominator > 0:
        numerator / denominator

    denominator == 0 and numerator > 0:
        +infinity

    denominator == 0 and numerator == 0:
        undefined (NaN)

    We do NOT use the dataset epsilon here.
    """

    numerator = float(numerator)
    denominator = float(denominator)

    if (
            not np.isfinite(numerator)
            or not np.isfinite(denominator)
    ):
        return np.nan

    if denominator == 0:

        if numerator > 0:
            return np.inf

        return np.nan

    return numerator / denominator


# ============================================================
# IEC 60599 RATIO METHOD
# ============================================================
#
# R1 = CH4 / H2
# R2 = C2H2 / C2H4
# R5 = C2H4 / C2H6
#
# PD:
#   R2 = non-significant
#   R1 < 0.1
#   R5 < 0.2
#
# D1:
#   R2 > 1
#   0.1 <= R1 <= 0.5
#   R5 > 1
#
# D2:
#   0.6 <= R2 <= 2.5
#   0.1 <= R1 <= 1
#   R5 > 2
#
# T1:
#   R2 = non-significant
#   R1 > 1
#   R5 < 1
#
# T2:
#   R2 < 0.1
#   R1 > 1
#   1 <= R5 <= 4
#
# T3:
#   R2 < 0.2
#   R1 > 1
#   R5 > 4
#
# IEC explicitly allows overlap between D1 and D2.
# We preserve that as Ambiguous_D1_D2 instead of
# forcing a single diagnosis.
# ============================================================

def iec60599_method(
        h2,
        ch4,
        c2h6,
        c2h4,
        c2h2
):

    r1 = calculate_ratio(
        ch4,
        h2
    )

    r2 = calculate_ratio(
        c2h2,
        c2h4
    )

    r5 = calculate_ratio(
        c2h4,
        c2h6
    )

    matches = []


    # --------------------------------------------------------
    # PD
    # R2 is non-significant
    # --------------------------------------------------------

    if (
            not np.isnan(r1)
            and not np.isnan(r5)
            and r1 < 0.1
            and r5 < 0.2
    ):
        matches.append(
            "PD"
        )


    # --------------------------------------------------------
    # D1
    # --------------------------------------------------------

    if (
            not np.isnan(r1)
            and not np.isnan(r2)
            and not np.isnan(r5)
            and r2 > 1.0
            and 0.1 <= r1 <= 0.5
            and r5 > 1.0
    ):
        matches.append(
            "D1"
        )


    # --------------------------------------------------------
    # D2
    # --------------------------------------------------------

    if (
            not np.isnan(r1)
            and not np.isnan(r2)
            and not np.isnan(r5)
            and 0.6 <= r2 <= 2.5
            and 0.1 <= r1 <= 1.0
            and r5 > 2.0
    ):
        matches.append(
            "D2"
        )


    # --------------------------------------------------------
    # T1
    # R2 is non-significant
    # --------------------------------------------------------

    if (
            not np.isnan(r1)
            and not np.isnan(r5)
            and r1 > 1.0
            and r5 < 1.0
    ):
        matches.append(
            "T1"
        )


    # --------------------------------------------------------
    # T2
    # --------------------------------------------------------

    if (
            not np.isnan(r1)
            and not np.isnan(r2)
            and not np.isnan(r5)
            and r2 < 0.1
            and r1 > 1.0
            and 1.0 <= r5 <= 4.0
    ):
        matches.append(
            "T2"
        )


    # --------------------------------------------------------
    # T3
    # --------------------------------------------------------

    if (
            not np.isnan(r1)
            and not np.isnan(r2)
            and not np.isnan(r5)
            and r2 < 0.2
            and r1 > 1.0
            and r5 > 4.0
    ):
        matches.append(
            "T3"
        )


    # --------------------------------------------------------
    # UNIQUE MATCH
    # --------------------------------------------------------

    if len(matches) == 1:

        diagnosis = matches[0]


    # --------------------------------------------------------
    # IEC D1 / D2 OVERLAP
    # --------------------------------------------------------

    elif (
            len(matches) == 2
            and set(matches) == {
                "D1",
                "D2"
            }
    ):

        diagnosis = (
            "Ambiguous_D1_D2"
        )


    # --------------------------------------------------------
    # OTHER UNEXPECTED MULTIPLE MATCH
    # --------------------------------------------------------

    elif len(matches) > 1:

        diagnosis = (
                "Ambiguous_"
                + "_".join(
            sorted(matches)
        )
        )


    # --------------------------------------------------------
    # NO DIAGNOSIS
    # --------------------------------------------------------

    else:

        diagnosis = (
            "No_Diagnosis"
        )


    return (
        diagnosis,
        r1,
        r2,
        r5,
        "|".join(matches)
        if matches
        else ""
    )


# ============================================================
# LOAD DATA
# ============================================================

print(
    "=" * 80
)

print(
    "DGA FYP - IEC 60599 COMPARISON"
)

print(
    "=" * 80
)


df = pd.read_csv(
    DATA_PATH
)


required_columns = [
    "Sample_ID",
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm",
    "Fault_Class"
]


missing_columns = [

    column

    for column in required_columns

    if column not in df.columns
]


if missing_columns:

    raise ValueError(
        f"Missing columns: "
        f"{missing_columns}"
    )


print(
    "\nSamples:",
    len(df)
)


print(
    "\nReference classes:"
)

print(
    df[
        "Fault_Class"
    ]
    .value_counts()
    .sort_index()
)


# ============================================================
# APPLY IEC 60599
# ============================================================

records = []


for _, row in df.iterrows():

    (
        prediction,
        r1,
        r2,
        r5,
        matched_rules
    ) = iec60599_method(

        row["H2_ppm"],
        row["CH4_ppm"],
        row["C2H6_ppm"],
        row["C2H4_ppm"],
        row["C2H2_ppm"]
    )


    records.append({

        "Sample_ID":
            row["Sample_ID"],

        "Reference_Class":
            row["Fault_Class"],

        "IEC60599_Prediction":
            prediction,

        "Matched_IEC_Rules":
            matched_rules,

        "R1_CH4_H2":
            r1,

        "R2_C2H2_C2H4":
            r2,

        "R5_C2H4_C2H6":
            r5
    })


iec_df = pd.DataFrame(
    records
)


# ============================================================
# OVERALL DIAGNOSIS DISTRIBUTION
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "IEC 60599 DIAGNOSIS DISTRIBUTION"
)

print(
    "=" * 80
)


print(
    iec_df[
        "IEC60599_Prediction"
    ]
    .value_counts()
    .to_string()
)


# ============================================================
# FAULT-ONLY DATASET
# ============================================================
#
# IEC 60599 Table 1 diagnoses:
#
# PD, D1, D2, T1, T2, T3
#
# It does not provide a Normal class.
# Therefore primary performance evaluation excludes
# dataset Normal records.
# ============================================================

fault_classes = [
    "PD",
    "D1",
    "D2",
    "T1",
    "T2",
    "T3"
]


fault_df = (
    iec_df[
        iec_df[
            "Reference_Class"
        ]
        .isin(
            fault_classes
        )
    ]
        .copy()
)


print(
    "\nFault-only samples:",
    len(
        fault_df
    )
)


# ============================================================
# COVERAGE
# ============================================================

resolved_mask = (
    fault_df[
        "IEC60599_Prediction"
    ]
    .isin(
        fault_classes
    )
)


resolved_df = (
    fault_df[
        resolved_mask
    ]
    .copy()
)


ambiguous_mask = (
    fault_df[
        "IEC60599_Prediction"
    ]
    .str.startswith(
        "Ambiguous",
        na=False
    )
)


ambiguous_df = (
    fault_df[
        ambiguous_mask
    ]
    .copy()
)


no_diagnosis_df = (
    fault_df[
        fault_df[
            "IEC60599_Prediction"
        ]
        == "No_Diagnosis"
        ]
    .copy()
)


coverage = (
        len(
            resolved_df
        )
        / len(
    fault_df
)
)


print(
    "\n" + "=" * 80
)

print(
    "IEC 60599 COVERAGE"
)

print(
    "=" * 80
)


print(
    "Fault samples            :",
    len(
        fault_df
    )
)

print(
    "Single-class diagnoses   :",
    len(
        resolved_df
    )
)

print(
    "Ambiguous diagnoses      :",
    len(
        ambiguous_df
    )
)

print(
    "No diagnosis             :",
    len(
        no_diagnosis_df
    )
)

print(
    f"Single-class coverage     : "
    f"{coverage:.4f}"
)


# ============================================================
# IEC PERFORMANCE
# SINGLE-CLASS RESOLVED CASES
# ============================================================

y_true = (
    resolved_df[
        "Reference_Class"
    ]
)


y_pred = (
    resolved_df[
        "IEC60599_Prediction"
    ]
)


iec_accuracy = accuracy_score(
    y_true,
    y_pred
)


iec_macro_precision = precision_score(
    y_true,
    y_pred,
    labels=fault_classes,
    average="macro",
    zero_division=0
)


iec_macro_recall = recall_score(
    y_true,
    y_pred,
    labels=fault_classes,
    average="macro",
    zero_division=0
)


iec_macro_f1 = f1_score(
    y_true,
    y_pred,
    labels=fault_classes,
    average="macro",
    zero_division=0
)


print(
    "\n" + "=" * 80
)

print(
    "IEC 60599 PERFORMANCE"
)

print(
    "RESOLVED SINGLE-CLASS CASES ONLY"
)

print(
    "=" * 80
)


print(
    f"Accuracy        : "
    f"{iec_accuracy:.4f}"
)

print(
    f"Macro Precision : "
    f"{iec_macro_precision:.4f}"
)

print(
    f"Macro Recall    : "
    f"{iec_macro_recall:.4f}"
)

print(
    f"Macro F1        : "
    f"{iec_macro_f1:.4f}"
)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

report = classification_report(
    y_true,
    y_pred,
    labels=fault_classes,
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
    "IEC 60599 PER-CLASS PERFORMANCE"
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
    y_true,
    y_pred,
    labels=fault_classes
)


cm_df = pd.DataFrame(
    cm,
    index=fault_classes,
    columns=fault_classes
)


cm_df.index.name = "Actual"

cm_df.columns.name = "Predicted"


print(
    "\n" + "=" * 80
)

print(
    "IEC 60599 CONFUSION MATRIX"
)

print(
    "=" * 80
)


print(
    cm_df.to_string()
)


# ============================================================
# LOAD RF OOF RESULTS
# ============================================================

if not RF_OOF_FILE.exists():

    raise FileNotFoundError(
        "Missing RF OOF file:\n"
        f"{RF_OOF_FILE}"
    )


rf_df = pd.read_csv(
    RF_OOF_FILE
)


# ============================================================
# MERGE
# ============================================================

comparison_df = (
    iec_df
    .merge(

        rf_df[
            [
                "Sample_ID",
                "True_Class",
                "Predicted_Class",
                "Prediction_Confidence"
            ]
        ],

        on="Sample_ID",

        how="inner"
    )
)


if len(
        comparison_df
) != len(
    df
):

    raise ValueError(
        "IEC/RF merge did not return "
        "all dataset samples."
    )


# ============================================================
# ALL FAULT CASES
# ============================================================

comparison_fault_df = (
    comparison_df[
        comparison_df[
            "Reference_Class"
        ]
        .isin(
            fault_classes
        )
    ]
        .copy()
)


rf_all_fault_accuracy = accuracy_score(

    comparison_fault_df[
        "Reference_Class"
    ],

    comparison_fault_df[
        "Predicted_Class"
    ]
)


rf_all_fault_macro_f1 = f1_score(

    comparison_fault_df[
        "Reference_Class"
    ],

    comparison_fault_df[
        "Predicted_Class"
    ],

    labels=fault_classes,

    average="macro",

    zero_division=0
)


# ============================================================
# SAME IEC-RESOLVED CASES
# ============================================================

same_case_df = (
    comparison_fault_df[
        comparison_fault_df[
            "IEC60599_Prediction"
        ]
        .isin(
            fault_classes
        )
    ]
        .copy()
)


iec_same_accuracy = accuracy_score(

    same_case_df[
        "Reference_Class"
    ],

    same_case_df[
        "IEC60599_Prediction"
    ]
)


iec_same_macro_f1 = f1_score(

    same_case_df[
        "Reference_Class"
    ],

    same_case_df[
        "IEC60599_Prediction"
    ],

    labels=fault_classes,

    average="macro",

    zero_division=0
)


rf_same_accuracy = accuracy_score(

    same_case_df[
        "Reference_Class"
    ],

    same_case_df[
        "Predicted_Class"
    ]
)


rf_same_macro_f1 = f1_score(

    same_case_df[
        "Reference_Class"
    ],

    same_case_df[
        "Predicted_Class"
    ],

    labels=fault_classes,

    average="macro",

    zero_division=0
)


# ============================================================
# COMPARISON SUMMARY
# ============================================================

comparison_summary = pd.DataFrame([

    {
        "Method":
            "FeatureWiz + Random Forest",

        "Evaluation_Set":
            "All fault samples",

        "N":
            len(
                comparison_fault_df
            ),

        "Coverage":
            1.0,

        "Accuracy":
            rf_all_fault_accuracy,

        "Macro_F1":
            rf_all_fault_macro_f1
    },

    {
        "Method":
            "IEC 60599",

        "Evaluation_Set":
            "Resolved IEC single-class cases",

        "N":
            len(
                same_case_df
            ),

        "Coverage":
            coverage,

        "Accuracy":
            iec_same_accuracy,

        "Macro_F1":
            iec_same_macro_f1
    },

    {
        "Method":
            "FeatureWiz + Random Forest",

        "Evaluation_Set":
            "Same resolved IEC cases",

        "N":
            len(
                same_case_df
            ),

        "Coverage":
            coverage,

        "Accuracy":
            rf_same_accuracy,

        "Macro_F1":
            rf_same_macro_f1
    }

])


print(
    "\n" + "=" * 80
)

print(
    "IEC 60599 VS FEATUREWIZ + RANDOM FOREST"
)

print(
    "=" * 80
)


print(
    comparison_summary
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# SAVE
# ============================================================

iec_df.to_csv(
    IEC_PREDICTIONS_FILE,
    index=False
)


summary_df = pd.DataFrame([{

    "Total_Samples":
        len(
            iec_df
        ),

    "Fault_Samples":
        len(
            fault_df
        ),

    "Resolved_Single_Class":
        len(
            resolved_df
        ),

    "Ambiguous_Diagnoses":
        len(
            ambiguous_df
        ),

    "No_Diagnosis":
        len(
            no_diagnosis_df
        ),

    "Coverage":
        coverage,

    "Accuracy_Resolved":
        iec_accuracy,

    "Macro_Precision_Resolved":
        iec_macro_precision,

    "Macro_Recall_Resolved":
        iec_macro_recall,

    "Macro_F1_Resolved":
        iec_macro_f1
}])


summary_df.to_csv(
    IEC_SUMMARY_FILE,
    index=False
)


report_df.to_csv(
    IEC_REPORT_FILE
)


cm_df.to_csv(
    IEC_CONFUSION_FILE
)


comparison_summary.to_csv(
    IEC_RF_COMPARISON_FILE,
    index=False
)


print(
    "\nSaved:"
)

print(
    IEC_PREDICTIONS_FILE
)

print(
    IEC_SUMMARY_FILE
)

print(
    IEC_REPORT_FILE
)

print(
    IEC_CONFUSION_FILE
)

print(
    IEC_RF_COMPARISON_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "IEC 60599 COMPARISON COMPLETED"
)

print(
    "=" * 80
)