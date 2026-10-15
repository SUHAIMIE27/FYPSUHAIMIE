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

ROGERS_PREDICTIONS_FILE = (
        OUTPUT_DIR
        / "Rogers_Ratio_predictions.csv"
)

ROGERS_SUMMARY_FILE = (
        OUTPUT_DIR
        / "Rogers_Ratio_summary.csv"
)

ROGERS_REPORT_FILE = (
        OUTPUT_DIR
        / "Rogers_Ratio_classification_report.csv"
)

ROGERS_CONFUSION_FILE = (
        OUTPUT_DIR
        / "Rogers_Ratio_confusion_matrix.csv"
)

ROGERS_RF_COMPARISON_FILE = (
        OUTPUT_DIR
        / "Rogers_vs_FeatureWiz_RF.csv"
)


# ============================================================
# RATIO FUNCTION
# ============================================================

def calculate_ratio(
        numerator,
        denominator
):
    """
    Conventional ratio treatment:

    denominator > 0:
        normal division

    denominator == 0 and numerator > 0:
        positive infinity

    denominator == 0 and numerator == 0:
        undefined -> NaN

    We intentionally do NOT use the dataset's 0.0001
    epsilon here because Rogers is being evaluated as an
    independent conventional diagnostic method.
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
# IEEE C57.104 ROGERS RATIO METHOD
# ============================================================
#
# R1 = CH4 / H2
# R2 = C2H2 / C2H4
# R5 = C2H4 / C2H6
#
# IEEE C57.104-2019 cases:
#
# Case 0:
# R2 < 0.1
# 0.1 <= R1 <= 1
# R5 < 1
# Unit normal
#
# Case 1:
# R2 < 0.1
# R1 < 0.1
# R5 < 1
# Low-energy-density arcing / PD
#
# Case 2:
# 0.1 <= R2 <= 3
# 0.1 <= R1 <= 1
# R5 > 3
# High-energy arcing
#
# Case 3:
# R2 < 0.1
# 0.1 <= R1 <= 1
# 1 <= R5 <= 3
# Low-temperature thermal
#
# Case 4:
# R2 < 0.1
# R1 > 1
# 1 <= R5 <= 3
# Thermal < 700 C
#
# Case 5:
# R2 < 0.1
# R1 > 1
# R5 > 3
# Thermal > 700 C
#
# Any other combination:
# No_Diagnosis
# ============================================================

def rogers_ratio_method(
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


    # ========================================================
    # UNDEFINED RATIOS
    # ========================================================

    if (
            np.isnan(r1)
            or np.isnan(r2)
            or np.isnan(r5)
    ):

        return (
            "No_Diagnosis",
            "Undefined_Ratio",
            r1,
            r2,
            r5
        )


    # ========================================================
    # CASE 0 - NORMAL
    # ========================================================

    if (
            r2 < 0.1
            and 0.1 <= r1 <= 1.0
            and r5 < 1.0
    ):

        return (
            "Normal",
            "Case_0_Unit_Normal",
            r1,
            r2,
            r5
        )


    # ========================================================
    # CASE 1 - PD
    # ========================================================

    if (
            r2 < 0.1
            and r1 < 0.1
            and r5 < 1.0
    ):

        return (
            "PD",
            "Case_1_Low_Energy_Density_Arcing_PD",
            r1,
            r2,
            r5
        )


    # ========================================================
    # CASE 2 - HIGH ENERGY ARCING
    # ========================================================

    if (
            0.1 <= r2 <= 3.0
            and 0.1 <= r1 <= 1.0
            and r5 > 3.0
    ):

        return (
            "Discharge",
            "Case_2_High_Energy_Arcing",
            r1,
            r2,
            r5
        )


    # ========================================================
    # CASE 3 - LOW-TEMPERATURE THERMAL
    # ========================================================

    if (
            r2 < 0.1
            and 0.1 <= r1 <= 1.0
            and 1.0 <= r5 <= 3.0
    ):

        return (
            "T1",
            "Case_3_Low_Temperature_Thermal",
            r1,
            r2,
            r5
        )


    # ========================================================
    # CASE 4 - THERMAL < 700 C
    # ========================================================

    if (
            r2 < 0.1
            and r1 > 1.0
            and 1.0 <= r5 <= 3.0
    ):

        return (
            "T2",
            "Case_4_Thermal_LT_700C",
            r1,
            r2,
            r5
        )


    # ========================================================
    # CASE 5 - THERMAL > 700 C
    # ========================================================

    if (
            r2 < 0.1
            and r1 > 1.0
            and r5 > 3.0
    ):

        return (
            "T3",
            "Case_5_Thermal_GT_700C",
            r1,
            r2,
            r5
        )


    # ========================================================
    # NO MATCH
    # ========================================================

    return (
        "No_Diagnosis",
        "No_Matching_Rogers_Case",
        r1,
        r2,
        r5
    )


# ============================================================
# COLLAPSE DATASET CLASSES TO ROGERS-COMPATIBLE TAXONOMY
# ============================================================

def collapse_reference_class(
        fault_class
):

    if fault_class in {
        "D1",
        "D2"
    }:
        return "Discharge"

    return fault_class


# ============================================================
# LOAD DATA
# ============================================================

print("=" * 80)
print("DGA FYP - ROGERS RATIO METHOD COMPARISON")
print("=" * 80)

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
    "\nOriginal reference classes:"
)

print(
    df[
        "Fault_Class"
    ]
    .value_counts()
    .sort_index()
)


# ============================================================
# APPLY ROGERS METHOD
# ============================================================

records = []


for _, row in df.iterrows():

    (
        mapped_prediction,
        native_diagnosis,
        r1,
        r2,
        r5
    ) = rogers_ratio_method(

        row["H2_ppm"],
        row["CH4_ppm"],
        row["C2H6_ppm"],
        row["C2H4_ppm"],
        row["C2H2_ppm"]
    )


    records.append({

        "Sample_ID":
            row["Sample_ID"],

        "Reference_Class_Original":
            row["Fault_Class"],

        "Reference_Class_Rogers":
            collapse_reference_class(
                row["Fault_Class"]
            ),

        "Rogers_Prediction":
            mapped_prediction,

        "Rogers_Native_Diagnosis":
            native_diagnosis,

        "R1_CH4_H2":
            r1,

        "R2_C2H2_C2H4":
            r2,

        "R5_C2H4_C2H6":
            r5
    })


rogers_df = pd.DataFrame(
    records
)


# ============================================================
# DISTRIBUTION
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "ROGERS DIAGNOSIS DISTRIBUTION"
)

print(
    "=" * 80
)


print(
    rogers_df[
        "Rogers_Prediction"
    ]
    .value_counts(
        dropna=False
    )
    .to_string()
)


print(
    "\nNative Rogers cases:"
)


print(
    rogers_df[
        "Rogers_Native_Diagnosis"
    ]
    .value_counts(
        dropna=False
    )
    .to_string()
)


# ============================================================
# COVERAGE
# ============================================================

rogers_classes = [
    "Normal",
    "PD",
    "Discharge",
    "T1",
    "T2",
    "T3"
]


resolved_mask = (
    rogers_df[
        "Rogers_Prediction"
    ]
    .isin(
        rogers_classes
    )
)


resolved_df = (
    rogers_df[
        resolved_mask
    ]
    .copy()
)


no_diagnosis_df = (
    rogers_df[
        ~resolved_mask
    ]
    .copy()
)


coverage = (
        len(
            resolved_df
        )
        / len(
    rogers_df
)
)


print(
    "\n" + "=" * 80
)

print(
    "ROGERS COVERAGE"
)

print(
    "=" * 80
)


print(
    "Total samples          :",
    len(
        rogers_df
    )
)

print(
    "Resolved diagnoses     :",
    len(
        resolved_df
    )
)

print(
    "No diagnosis           :",
    len(
        no_diagnosis_df
    )
)

print(
    f"Coverage               : "
    f"{coverage:.4f}"
)


# ============================================================
# PERFORMANCE ON RESOLVED CASES
# ============================================================

y_true = (
    resolved_df[
        "Reference_Class_Rogers"
    ]
)

y_pred = (
    resolved_df[
        "Rogers_Prediction"
    ]
)


rogers_accuracy = accuracy_score(
    y_true,
    y_pred
)


rogers_macro_precision = precision_score(
    y_true,
    y_pred,
    labels=rogers_classes,
    average="macro",
    zero_division=0
)


rogers_macro_recall = recall_score(
    y_true,
    y_pred,
    labels=rogers_classes,
    average="macro",
    zero_division=0
)


rogers_macro_f1 = f1_score(
    y_true,
    y_pred,
    labels=rogers_classes,
    average="macro",
    zero_division=0
)


print(
    "\n" + "=" * 80
)

print(
    "ROGERS PERFORMANCE"
)

print(
    "RESOLVED CASES ONLY"
)

print(
    "=" * 80
)


print(
    f"Accuracy        : "
    f"{rogers_accuracy:.4f}"
)

print(
    f"Macro Precision : "
    f"{rogers_macro_precision:.4f}"
)

print(
    f"Macro Recall    : "
    f"{rogers_macro_recall:.4f}"
)

print(
    f"Macro F1        : "
    f"{rogers_macro_f1:.4f}"
)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

report = classification_report(
    y_true,
    y_pred,
    labels=rogers_classes,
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
    "ROGERS PER-CLASS PERFORMANCE"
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
    labels=rogers_classes
)


cm_df = pd.DataFrame(
    cm,
    index=rogers_classes,
    columns=rogers_classes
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
    "ROGERS CONFUSION MATRIX"
)

print(
    "=" * 80
)


print(
    cm_df.to_string()
)


# ============================================================
# LOAD FEATUREWIZ + RF OOF PREDICTIONS
# ============================================================

if not RF_OOF_FILE.exists():

    raise FileNotFoundError(
        "Missing file:\n"
        f"{RF_OOF_FILE}"
    )


rf_df = pd.read_csv(
    RF_OOF_FILE
)


# ============================================================
# COLLAPSE RF D1/D2 INTO DISCHARGE
# ============================================================

rf_df[
    "RF_Prediction_Rogers"
] = (
    rf_df[
        "Predicted_Class"
    ]
    .apply(
        collapse_reference_class
    )
)


rf_df[
    "Reference_Class_Rogers"
] = (
    rf_df[
        "True_Class"
    ]
    .apply(
        collapse_reference_class
    )
)


# ============================================================
# MERGE
# ============================================================

comparison_df = (
    rogers_df
    .merge(

        rf_df[
            [
                "Sample_ID",
                "True_Class",
                "Predicted_Class",
                "RF_Prediction_Rogers",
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
        "RF/Rogers merge did not return "
        "all dataset samples."
    )


# ============================================================
# RF ON ALL SAMPLES
# ROGERS-COMPATIBLE TAXONOMY
# ============================================================

rf_all_accuracy = accuracy_score(

    comparison_df[
        "Reference_Class_Rogers"
    ],

    comparison_df[
        "RF_Prediction_Rogers"
    ]
)


rf_all_macro_f1 = f1_score(

    comparison_df[
        "Reference_Class_Rogers"
    ],

    comparison_df[
        "RF_Prediction_Rogers"
    ],

    labels=rogers_classes,

    average="macro",

    zero_division=0
)


# ============================================================
# EXACT SAME RESOLVED ROGERS CASES
# ============================================================

same_case_df = (
    comparison_df[
        comparison_df[
            "Rogers_Prediction"
        ]
        .isin(
            rogers_classes
        )
    ]
        .copy()
)


rogers_same_accuracy = accuracy_score(

    same_case_df[
        "Reference_Class_Rogers"
    ],

    same_case_df[
        "Rogers_Prediction"
    ]
)


rogers_same_macro_f1 = f1_score(

    same_case_df[
        "Reference_Class_Rogers"
    ],

    same_case_df[
        "Rogers_Prediction"
    ],

    labels=rogers_classes,

    average="macro",

    zero_division=0
)


rf_same_accuracy = accuracy_score(

    same_case_df[
        "Reference_Class_Rogers"
    ],

    same_case_df[
        "RF_Prediction_Rogers"
    ]
)


rf_same_macro_f1 = f1_score(

    same_case_df[
        "Reference_Class_Rogers"
    ],

    same_case_df[
        "RF_Prediction_Rogers"
    ],

    labels=rogers_classes,

    average="macro",

    zero_division=0
)


# ============================================================
# COMPARISON TABLE
# ============================================================

comparison_summary = pd.DataFrame([

    {
        "Method":
            "FeatureWiz + Random Forest",

        "Evaluation_Set":
            "All samples, Rogers-compatible taxonomy",

        "N":
            len(
                comparison_df
            ),

        "Coverage":
            1.0,

        "Accuracy":
            rf_all_accuracy,

        "Macro_F1":
            rf_all_macro_f1
    },

    {
        "Method":
            "Rogers Ratio Method",

        "Evaluation_Set":
            "Resolved Rogers cases",

        "N":
            len(
                same_case_df
            ),

        "Coverage":
            coverage,

        "Accuracy":
            rogers_same_accuracy,

        "Macro_F1":
            rogers_same_macro_f1
    },

    {
        "Method":
            "FeatureWiz + Random Forest",

        "Evaluation_Set":
            "Same resolved Rogers cases",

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
    "ROGERS VS FEATUREWIZ + RANDOM FOREST"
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
# SAVE RESULTS
# ============================================================

rogers_df.to_csv(
    ROGERS_PREDICTIONS_FILE,
    index=False
)


summary_df = pd.DataFrame([{

    "Total_Samples":
        len(
            rogers_df
        ),

    "Resolved_Diagnoses":
        len(
            resolved_df
        ),

    "No_Diagnosis":
        len(
            no_diagnosis_df
        ),

    "Coverage":
        coverage,

    "Accuracy_Resolved":
        rogers_accuracy,

    "Macro_Precision_Resolved":
        rogers_macro_precision,

    "Macro_Recall_Resolved":
        rogers_macro_recall,

    "Macro_F1_Resolved":
        rogers_macro_f1
}])


summary_df.to_csv(
    ROGERS_SUMMARY_FILE,
    index=False
)


report_df.to_csv(
    ROGERS_REPORT_FILE
)


cm_df.to_csv(
    ROGERS_CONFUSION_FILE
)


comparison_summary.to_csv(
    ROGERS_RF_COMPARISON_FILE,
    index=False
)


print(
    "\nSaved:"
)

print(
    ROGERS_PREDICTIONS_FILE
)

print(
    ROGERS_SUMMARY_FILE
)

print(
    ROGERS_REPORT_FILE
)

print(
    ROGERS_CONFUSION_FILE
)

print(
    ROGERS_RF_COMPARISON_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "ROGERS RATIO COMPARISON COMPLETED"
)

print(
    "=" * 80
)