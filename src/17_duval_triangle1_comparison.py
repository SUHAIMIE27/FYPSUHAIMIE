from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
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

OOF_RF_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_OOF_predictions.csv"
)

DUVAL_OUTPUT_FILE = (
        OUTPUT_DIR
        / "Duval_Triangle1_predictions.csv"
)

DUVAL_SUMMARY_FILE = (
        OUTPUT_DIR
        / "Duval_Triangle1_summary.csv"
)

DUVAL_CLASS_REPORT_FILE = (
        OUTPUT_DIR
        / "Duval_Triangle1_classification_report.csv"
)

DUVAL_CONFUSION_FILE = (
        OUTPUT_DIR
        / "Duval_Triangle1_confusion_matrix.csv"
)

DUVAL_RF_COMPARISON_FILE = (
        OUTPUT_DIR
        / "Duval_vs_FeatureWiz_RF.csv"
)


# ============================================================
# DUVAL TRIANGLE 1
# ============================================================
#
# Input percentages:
#
# %CH4
# %C2H4
# %C2H2
#
# Each percentage is relative to:
#
# CH4 + C2H4 + C2H2
#
# Zones:
# PD, D1, D2, DT, T1, T2, T3
#
# DT = mixed thermal/electrical fault region.
#
# There is NO Normal zone in Duval Triangle 1.
# ============================================================

def duval_triangle_1(
        ch4,
        c2h4,
        c2h2
):

    total = (
            ch4
            + c2h4
            + c2h2
    )

    # No usable Duval point
    if (
            not np.isfinite(total)
            or total <= 0
    ):

        return (
            "No_Diagnosis",
            np.nan,
            np.nan,
            np.nan
        )


    p_ch4 = (
            100.0
            * ch4
            / total
    )

    p_c2h4 = (
            100.0
            * c2h4
            / total
    )

    p_c2h2 = (
            100.0
            * c2h2
            / total
    )


    # ========================================================
    # PD
    # ========================================================

    if p_ch4 >= 98:

        diagnosis = "PD"


    # ========================================================
    # T1
    # ========================================================

    elif (
            p_ch4 < 98
            and p_c2h4 < 20
            and p_c2h2 < 4
    ):

        diagnosis = "T1"


    # ========================================================
    # T2
    # ========================================================

    elif (
            p_c2h4 >= 20
            and p_c2h4 < 50
            and p_c2h2 < 4
    ):

        diagnosis = "T2"


    # ========================================================
    # T3
    # ========================================================

    elif (
            p_c2h4 >= 50
            and p_c2h2 < 15
    ):

        diagnosis = "T3"


    # ========================================================
    # D1
    # ========================================================

    elif (
            p_c2h4 < 23
            and p_c2h2 >= 13
    ):

        diagnosis = "D1"


    # ========================================================
    # D2
    # ========================================================

    elif (
            (
                    p_c2h4 >= 23
                    and p_c2h4 < 40
                    and p_c2h2 >= 13
                    and p_c2h2 < 29
            )
            or
            (
                    p_c2h4 >= 23
                    and p_c2h2 >= 29
            )
    ):

        diagnosis = "D2"


    # ========================================================
    # DT
    # ========================================================
    #
    # Mixed thermal/electrical zone
    # ========================================================

    elif (
            (
                    p_c2h4 < 50
                    and p_c2h2 >= 4
                    and p_c2h2 < 13
            )
            or
            (
                    p_c2h4 >= 40
                    and p_c2h4 < 50
                    and p_c2h2 >= 13
                    and p_c2h2 < 29
            )
            or
            (
                    p_c2h4 >= 50
                    and p_c2h2 >= 15
                    and p_c2h2 < 29
            )
    ):

        diagnosis = "DT"


    # ========================================================
    # SAFETY FALLBACK
    # ========================================================

    else:

        diagnosis = "No_Diagnosis"


    return (
        diagnosis,
        p_ch4,
        p_c2h4,
        p_c2h2
    )


# ============================================================
# LOAD DATA
# ============================================================

print(
    "=" * 80
)

print(
    "DGA FYP - DUVAL TRIANGLE 1 COMPARISON"
)

print(
    "=" * 80
)


df = pd.read_csv(
    DATA_PATH
)


required_columns = [
    "Sample_ID",
    "CH4_ppm",
    "C2H4_ppm",
    "C2H2_ppm",
    "Fault_Class"
]


missing_columns = [

    column

    for column
    in required_columns

    if column
       not in df.columns
]


if missing_columns:

    raise ValueError(
        f"Missing required columns: "
        f"{missing_columns}"
    )


print(
    "\nSamples:",
    len(df)
)


print(
    "Reference classes:"
)

print(
    df[
        "Fault_Class"
    ]
    .value_counts()
    .sort_index()
)


# ============================================================
# APPLY DUVAL TRIANGLE 1
# ============================================================

duval_results = []


for _, row in df.iterrows():

    (
        diagnosis,
        p_ch4,
        p_c2h4,
        p_c2h2
    ) = duval_triangle_1(

        float(
            row["CH4_ppm"]
        ),

        float(
            row["C2H4_ppm"]
        ),

        float(
            row["C2H2_ppm"]
        )
    )


    duval_results.append({

        "Sample_ID":
            row["Sample_ID"],

        "Reference_Class":
            row["Fault_Class"],

        "Duval_Prediction":
            diagnosis,

        "Duval_CH4_Percent":
            p_ch4,

        "Duval_C2H4_Percent":
            p_c2h4,

        "Duval_C2H2_Percent":
            p_c2h2
    })


duval_df = pd.DataFrame(
    duval_results
)


# ============================================================
# CHECK PERCENTAGES
# ============================================================

valid_percentage_rows = (
    duval_df[
        [
            "Duval_CH4_Percent",
            "Duval_C2H4_Percent",
            "Duval_C2H2_Percent"
        ]
    ]
    .notna()
    .all(axis=1)
)


percentage_sum = (

    duval_df.loc[
        valid_percentage_rows,
        [
            "Duval_CH4_Percent",
            "Duval_C2H4_Percent",
            "Duval_C2H2_Percent"
        ]
    ]
    .sum(axis=1)
)


if not np.allclose(
        percentage_sum,
        100.0
):

    raise ValueError(
        "Duval percentages do not sum to 100."
    )


# ============================================================
# DIAGNOSIS DISTRIBUTION
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "DUVAL DIAGNOSIS DISTRIBUTION"
)

print(
    "=" * 80
)


print(
    duval_df[
        "Duval_Prediction"
    ]
    .value_counts()
    .to_string()
)


# ============================================================
# IMPORTANT:
# DUVAL TRIANGLE 1 DOES NOT CONTAIN NORMAL
# ============================================================
#
# Therefore the primary comparison is made on the
# known-fault subset:
#
# PD, D1, D2, T1, T2, T3
#
# Normal cases are NOT relabelled.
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
    duval_df[
        duval_df[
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

single_fault_mask = (
    fault_df[
        "Duval_Prediction"
    ]
    .isin(
        fault_classes
    )
)


resolved_df = (
    fault_df[
        single_fault_mask
    ]
    .copy()
)


mixed_dt_count = int(

    (
            fault_df[
                "Duval_Prediction"
            ]
            == "DT"
    )
    .sum()
)


no_diagnosis_count = int(

    (
            fault_df[
                "Duval_Prediction"
            ]
            == "No_Diagnosis"
    )
    .sum()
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
    "DUVAL COVERAGE"
)

print(
    "=" * 80
)


print(
    "Fault samples             :",
    len(
        fault_df
    )
)

print(
    "Single-fault diagnoses    :",
    len(
        resolved_df
    )
)

print(
    "DT mixed diagnoses        :",
    mixed_dt_count
)

print(
    "No diagnosis              :",
    no_diagnosis_count
)

print(
    f"Single-fault coverage      : "
    f"{coverage:.4f}"
)


# ============================================================
# DUVAL PERFORMANCE ON RESOLVED SINGLE-FAULT CASES
# ============================================================

duval_accuracy = accuracy_score(

    resolved_df[
        "Reference_Class"
    ],

    resolved_df[
        "Duval_Prediction"
    ]
)


duval_macro_precision = precision_score(

    resolved_df[
        "Reference_Class"
    ],

    resolved_df[
        "Duval_Prediction"
    ],

    labels=fault_classes,

    average="macro",

    zero_division=0
)


duval_macro_recall = recall_score(

    resolved_df[
        "Reference_Class"
    ],

    resolved_df[
        "Duval_Prediction"
    ],

    labels=fault_classes,

    average="macro",

    zero_division=0
)


duval_macro_f1 = f1_score(

    resolved_df[
        "Reference_Class"
    ],

    resolved_df[
        "Duval_Prediction"
    ],

    labels=fault_classes,

    average="macro",

    zero_division=0
)


print(
    "\n" + "=" * 80
)

print(
    "DUVAL PERFORMANCE"
)

print(
    "RESOLVED SINGLE-FAULT CASES ONLY"
)

print(
    "=" * 80
)


print(
    f"Accuracy        : "
    f"{duval_accuracy:.4f}"
)

print(
    f"Macro Precision : "
    f"{duval_macro_precision:.4f}"
)

print(
    f"Macro Recall    : "
    f"{duval_macro_recall:.4f}"
)

print(
    f"Macro F1        : "
    f"{duval_macro_f1:.4f}"
)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

report = classification_report(

    resolved_df[
        "Reference_Class"
    ],

    resolved_df[
        "Duval_Prediction"
    ],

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
    "DUVAL PER-CLASS PERFORMANCE"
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

    resolved_df[
        "Reference_Class"
    ],

    resolved_df[
        "Duval_Prediction"
    ],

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
    "DUVAL CONFUSION MATRIX"
)

print(
    "=" * 80
)


print(
    cm_df.to_string()
)


# ============================================================
# LOAD FEATUREWIZ + RF OOF RESULTS
# ============================================================

if not OOF_RF_FILE.exists():

    raise FileNotFoundError(
        "Missing FeatureWiz RF OOF file:\n"
        f"{OOF_RF_FILE}"
    )


rf_df = pd.read_csv(
    OOF_RF_FILE
)


# ============================================================
# MERGE BY SAMPLE ID
# ============================================================

comparison_df = (

    duval_df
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


# ============================================================
# SAME FAULT-ONLY POPULATION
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


# ============================================================
# RF PERFORMANCE ON ALL FAULT SAMPLES
# ============================================================

rf_accuracy = accuracy_score(

    comparison_fault_df[
        "Reference_Class"
    ],

    comparison_fault_df[
        "Predicted_Class"
    ]
)


rf_macro_f1 = f1_score(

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
# RF PERFORMANCE ON EXACT SAME RESOLVED DUVAL CASES
# ============================================================

same_case_df = (

    comparison_fault_df[
        comparison_fault_df[
            "Duval_Prediction"
        ]
        .isin(
            fault_classes
        )
    ]
        .copy()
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


duval_same_accuracy = accuracy_score(

    same_case_df[
        "Reference_Class"
    ],

    same_case_df[
        "Duval_Prediction"
    ]
)


duval_same_macro_f1 = f1_score(

    same_case_df[
        "Reference_Class"
    ],

    same_case_df[
        "Duval_Prediction"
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
            rf_accuracy,

        "Macro_F1":
            rf_macro_f1
    },

    {
        "Method":
            "Duval Triangle 1",

        "Evaluation_Set":
            "Resolved Duval single-fault cases",

        "N":
            len(
                same_case_df
            ),

        "Coverage":
            coverage,

        "Accuracy":
            duval_same_accuracy,

        "Macro_F1":
            duval_same_macro_f1
    },

    {
        "Method":
            "FeatureWiz + Random Forest",

        "Evaluation_Set":
            "Same resolved Duval cases",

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
    "DUVAL VS FEATUREWIZ + RANDOM FOREST"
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

duval_df.to_csv(
    DUVAL_OUTPUT_FILE,
    index=False
)


summary_df = pd.DataFrame([{

    "Total_Samples":
        len(
            duval_df
        ),

    "Fault_Samples":
        len(
            fault_df
        ),

    "Resolved_Single_Fault":
        len(
            resolved_df
        ),

    "DT_Count":
        mixed_dt_count,

    "No_Diagnosis_Count":
        no_diagnosis_count,

    "Coverage":
        coverage,

    "Accuracy_Resolved":
        duval_accuracy,

    "Macro_F1_Resolved":
        duval_macro_f1
}])


summary_df.to_csv(
    DUVAL_SUMMARY_FILE,
    index=False
)


report_df.to_csv(
    DUVAL_CLASS_REPORT_FILE
)


cm_df.to_csv(
    DUVAL_CONFUSION_FILE
)


comparison_summary.to_csv(
    DUVAL_RF_COMPARISON_FILE,
    index=False
)


print(
    "\nSaved:"
)

print(
    DUVAL_OUTPUT_FILE
)

print(
    DUVAL_SUMMARY_FILE
)

print(
    DUVAL_CLASS_REPORT_FILE
)

print(
    DUVAL_CONFUSION_FILE
)

print(
    DUVAL_RF_COMPARISON_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "DUVAL TRIANGLE 1 COMPARISON COMPLETED"
)

print(
    "=" * 80
)