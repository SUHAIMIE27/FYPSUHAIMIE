from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

TOP_SHAP_FEATURES = 20


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs"

FINAL_DIR = (
        OUTPUT_DIR
        / "FINAL_RESULTS"
)

FINAL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ------------------------------------------------------------
# MODEL PERFORMANCE
# ------------------------------------------------------------

A1_FILE = (
        OUTPUT_DIR
        / "A1_raw_gas_baseline_results.csv"
)

A2_FILE = (
        OUTPUT_DIR
        / "A2_raw_plus_ratios_results.csv"
)

A3_FILE = (
        OUTPUT_DIR
        / "A3_physical_features_results.csv"
)

A4_FILE = (
        OUTPUT_DIR
        / "A4_expanded_features_results.csv"
)

FEATUREWIZ_FOLD_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_fold_results.csv"
)

MLJAR_FOLD_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_fold_results.csv"
)


# ------------------------------------------------------------
# STABILITY
# ------------------------------------------------------------

STABILITY_FILE = (
        OUTPUT_DIR
        / "Feature_Selection_Stability_Summary.csv"
)


# ------------------------------------------------------------
# STATISTICAL COMPARISON A4 / FEATUREWIZ / MLJAR
# ------------------------------------------------------------

SELECTOR_STATS_FILE = (
        OUTPUT_DIR
        / "A4_FeatureWiz_MLJAR_statistical_comparison.csv"
)


# ------------------------------------------------------------
# CONVENTIONAL COMPARISON
# ------------------------------------------------------------

CONVENTIONAL_SUMMARY_FILE = (
        OUTPUT_DIR
        / "Conventional_vs_RF_summary.csv"
)

CONVENTIONAL_STATS_FILE = (
        OUTPUT_DIR
        / "Conventional_vs_RF_McNemar.csv"
)

DUVAL_SUMMARY_FILE = (
        OUTPUT_DIR
        / "Duval_Triangle1_summary.csv"
)

ROGERS_SUMMARY_FILE = (
        OUTPUT_DIR
        / "Rogers_Ratio_summary.csv"
)

IEC_SUMMARY_FILE = (
        OUTPUT_DIR
        / "IEC60599_summary.csv"
)


# ------------------------------------------------------------
# FINAL RF DIAGNOSTICS
# ------------------------------------------------------------

CLASS_REPORT_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_classification_report.csv"
)


# ------------------------------------------------------------
# SHAP
# ------------------------------------------------------------

SHAP_DIR = (
        OUTPUT_DIR
        / "SHAP_FeatureWiz_RF"
)

GLOBAL_SHAP_FILE = (
        SHAP_DIR
        / "global_shap_importance.csv"
)

CLASS_SHAP_FILE = (
        SHAP_DIR
        / "class_specific_shap_importance.csv"
)


# ------------------------------------------------------------
# OUTPUT FILES
# ------------------------------------------------------------

TABLE1_FILE = (
        FINAL_DIR
        / "Table_1_A1_to_A5_Model_Performance.csv"
)

TABLE2_FILE = (
        FINAL_DIR
        / "Table_2_FeatureWiz_vs_MLJAR.csv"
)

TABLE3_FILE = (
        FINAL_DIR
        / "Table_3_Feature_Selection_Stability.csv"
)

TABLE4_FILE = (
        FINAL_DIR
        / "Table_4_Conventional_vs_RF.csv"
)

TABLE5_FILE = (
        FINAL_DIR
        / "Table_5_Statistical_Significance.csv"
)

TABLE6_FILE = (
        FINAL_DIR
        / "Table_6_Final_RF_Per_Class_Performance.csv"
)

TABLE7_FILE = (
        FINAL_DIR
        / "Table_7_Top_SHAP_Features.csv"
)

TABLE8_FILE = (
        FINAL_DIR
        / "Table_8_Top_SHAP_Features_By_Class.csv"
)

TEXT_SUMMARY_FILE = (
        FINAL_DIR
        / "FINAL_RESULTS_SUMMARY.txt"
)

EXCEL_FILE = (
        FINAL_DIR
        / "FYP_Final_Results_Tables.xlsx"
)


# ============================================================
# HELPERS
# ============================================================

def require_file(path):

    if not path.exists():

        raise FileNotFoundError(
            f"Required file not found:\n{path}"
        )


def normalize_column_name(
        name
):

    return (
        str(name)
        .lower()
        .replace(" ", "")
        .replace("_", "")
        .replace("-", "")
        .replace("%", "")
        .replace("(", "")
        .replace(")", "")
    )


def find_column(
        dataframe,
        candidates,
        required=True
):

    normalized_columns = {

        normalize_column_name(column):
            column

        for column
        in dataframe.columns
    }


    for candidate in candidates:

        normalized_candidate = (
            normalize_column_name(
                candidate
            )
        )

        if (
                normalized_candidate
                in normalized_columns
        ):

            return (
                normalized_columns[
                    normalized_candidate
                ]
            )


    if required:

        raise ValueError(
            "Could not find any of these columns:\n"
            f"{candidates}\n\n"
            "Available columns:\n"
            f"{list(dataframe.columns)}"
        )


    return None


# ============================================================
# SUMMARY FILE PARSER
# ============================================================

def summarize_model_file(
        path,
        representation
):

    require_file(
        path
    )


    dataframe = pd.read_csv(
        path
    )


    model_column = find_column(
        dataframe,
        [
            "Model",
            "Classifier"
        ]
    )


    # ========================================================
    # CASE 1:
    # FOLD-LEVEL RESULTS
    # ========================================================

    fold_column = find_column(
        dataframe,
        [
            "Fold"
        ],
        required=False
    )


    accuracy_direct = find_column(
        dataframe,
        [
            "Accuracy"
        ],
        required=False
    )


    macro_f1_direct = find_column(
        dataframe,
        [
            "Macro_F1",
            "Macro F1"
        ],
        required=False
    )


    if (
            fold_column is not None
            and accuracy_direct is not None
            and macro_f1_direct is not None
    ):

        grouped = (
            dataframe
            .groupby(
                model_column
            )
            .agg(
                Accuracy_Mean=(
                    accuracy_direct,
                    "mean"
                ),
                Accuracy_SD=(
                    accuracy_direct,
                    lambda x:
                    x.std(
                        ddof=1
                    )
                ),
                Macro_F1_Mean=(
                    macro_f1_direct,
                    "mean"
                ),
                Macro_F1_SD=(
                    macro_f1_direct,
                    lambda x:
                    x.std(
                        ddof=1
                    )
                )
            )
            .reset_index()
        )


        grouped = (
            grouped
            .rename(
                columns={
                    model_column:
                        "Model"
                }
            )
        )


        grouped.insert(
            0,
            "Representation",
            representation
        )


        return grouped


    # ========================================================
    # CASE 2:
    # ALREADY-SUMMARIZED RESULTS
    # ========================================================

    accuracy_mean_column = find_column(
        dataframe,
        [
            "Accuracy_Mean",
            "Mean_Accuracy",
            "Mean Accuracy"
        ]
    )


    accuracy_sd_column = find_column(
        dataframe,
        [
            "Accuracy_SD",
            "SD_Accuracy",
            "Accuracy Std",
            "Accuracy_Std"
        ]
    )


    macro_f1_mean_column = find_column(
        dataframe,
        [
            "Macro_F1_Mean",
            "Mean_Macro_F1",
            "Mean Macro F1",
            "MacroF1_Mean"
        ]
    )


    macro_f1_sd_column = find_column(
        dataframe,
        [
            "Macro_F1_SD",
            "SD_Macro_F1",
            "Macro F1 Std",
            "Macro_F1_Std",
            "MacroF1_SD"
        ]
    )


    result = pd.DataFrame({

        "Representation":
            representation,

        "Model":
            dataframe[
                model_column
            ],

        "Accuracy_Mean":
            dataframe[
                accuracy_mean_column
            ],

        "Accuracy_SD":
            dataframe[
                accuracy_sd_column
            ],

        "Macro_F1_Mean":
            dataframe[
                macro_f1_mean_column
            ],

        "Macro_F1_SD":
            dataframe[
                macro_f1_sd_column
            ]
    })


    return result


# ============================================================
# START
# ============================================================

print(
    "=" * 90
)

print(
    "DGA FYP - FINAL RESULTS CONSOLIDATION"
)

print(
    "=" * 90
)


# ============================================================
# TABLE 1
# A1 TO A5 MODEL PERFORMANCE
# ============================================================

print(
    "\nBuilding Table 1..."
)


performance_frames = []


performance_frames.append(

    summarize_model_file(
        A1_FILE,
        "A1 - Raw gases"
    )
)


performance_frames.append(

    summarize_model_file(
        A2_FILE,
        "A2 - Raw + ratios"
    )
)


performance_frames.append(

    summarize_model_file(
        A3_FILE,
        "A3 - Physical features"
    )
)


performance_frames.append(

    summarize_model_file(
        A4_FILE,
        "A4 - Expanded features"
    )
)


performance_frames.append(

    summarize_model_file(
        FEATUREWIZ_FOLD_FILE,
        "A5 - FeatureWiz"
    )
)


performance_frames.append(

    summarize_model_file(
        MLJAR_FOLD_FILE,
        "A5 - MLJAR"
    )
)


table1 = pd.concat(
    performance_frames,
    ignore_index=True
)


representation_order = {

    "A1 - Raw gases":
        1,

    "A2 - Raw + ratios":
        2,

    "A3 - Physical features":
        3,

    "A4 - Expanded features":
        4,

    "A5 - FeatureWiz":
        5,

    "A5 - MLJAR":
        6
}


model_order = {

    "Random Forest":
        1,

    "SVM-RBF":
        2,

    "Decision Tree":
        3,

    "kNN":
        4,

    "MLP":
        5
}


table1[
    "_Representation_Order"
] = (
    table1[
        "Representation"
    ]
    .map(
        representation_order
    )
)


table1[
    "_Model_Order"
] = (
    table1[
        "Model"
    ]
    .map(
        model_order
    )
    .fillna(
        99
    )
)


table1 = (
    table1
    .sort_values(
        [
            "_Representation_Order",
            "_Model_Order"
        ]
    )
    .drop(
        columns=[
            "_Representation_Order",
            "_Model_Order"
        ]
    )
    .reset_index(
        drop=True
    )
)


# ============================================================
# ADD FEATURE COUNTS
# ============================================================

require_file(
    STABILITY_FILE
)


stability_raw = pd.read_csv(
    STABILITY_FILE
)


featurewiz_mean_features = float(

    stability_raw.loc[
        stability_raw[
            "Method"
        ]
        == "FeatureWiz",
        "Mean_Selected_Features"
    ]
    .iloc[0]
)


mljar_mean_features = float(

    stability_raw.loc[
        stability_raw[
            "Method"
        ]
        == "MLJAR",
        "Mean_Selected_Features"
    ]
    .iloc[0]
)


feature_count_mapping = {

    "A1 - Raw gases":
        5,

    "A2 - Raw + ratios":
        8,

    "A3 - Physical features":
        14,

    "A4 - Expanded features":
        651,

    "A5 - FeatureWiz":
        featurewiz_mean_features,

    "A5 - MLJAR":
        mljar_mean_features
}


table1[
    "Features"
] = (
    table1[
        "Representation"
    ]
    .map(
        feature_count_mapping
    )
)


table1[
    "Accuracy_Mean_SD"
] = (

        table1[
            "Accuracy_Mean"
        ]
        .map(
            lambda x:
            f"{x:.4f}"
        )

        + " ± "

        + table1[
            "Accuracy_SD"
        ]
        .map(
    lambda x:
    f"{x:.4f}"
)
)


table1[
    "Macro_F1_Mean_SD"
] = (

        table1[
            "Macro_F1_Mean"
        ]
        .map(
            lambda x:
            f"{x:.4f}"
        )

        + " ± "

        + table1[
            "Macro_F1_SD"
        ]
        .map(
    lambda x:
    f"{x:.4f}"
)
)


table1.to_csv(
    TABLE1_FILE,
    index=False
)


# ============================================================
# TABLE 2
# FEATUREWIZ VS MLJAR
# ============================================================

print(
    "Building Table 2..."
)


fw = (
    table1[
        table1[
            "Representation"
        ]
        == "A5 - FeatureWiz"
        ][
        [
            "Model",
            "Accuracy_Mean",
            "Accuracy_SD",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ]
    .copy()
)


fw = fw.rename(
    columns={

        "Accuracy_Mean":
            "FeatureWiz_Accuracy_Mean",

        "Accuracy_SD":
            "FeatureWiz_Accuracy_SD",

        "Macro_F1_Mean":
            "FeatureWiz_Macro_F1_Mean",

        "Macro_F1_SD":
            "FeatureWiz_Macro_F1_SD"
    }
)


mljar = (
    table1[
        table1[
            "Representation"
        ]
        == "A5 - MLJAR"
        ][
        [
            "Model",
            "Accuracy_Mean",
            "Accuracy_SD",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ]
    .copy()
)


mljar = mljar.rename(
    columns={

        "Accuracy_Mean":
            "MLJAR_Accuracy_Mean",

        "Accuracy_SD":
            "MLJAR_Accuracy_SD",

        "Macro_F1_Mean":
            "MLJAR_Macro_F1_Mean",

        "Macro_F1_SD":
            "MLJAR_Macro_F1_SD"
    }
)


table2 = (
    fw
    .merge(
        mljar,
        on="Model",
        how="inner"
    )
)


table2[
    "Macro_F1_Difference_FeatureWiz_minus_MLJAR"
] = (

        table2[
            "FeatureWiz_Macro_F1_Mean"
        ]

        - table2[
            "MLJAR_Macro_F1_Mean"
        ]
)


table2[
    "Accuracy_Difference_FeatureWiz_minus_MLJAR"
] = (

        table2[
            "FeatureWiz_Accuracy_Mean"
        ]

        - table2[
            "MLJAR_Accuracy_Mean"
        ]
)


table2[
    "_Model_Order"
] = (
    table2[
        "Model"
    ]
    .map(
        model_order
    )
    .fillna(
        99
    )
)


table2 = (
    table2
    .sort_values(
        "_Model_Order"
    )
    .drop(
        columns=[
            "_Model_Order"
        ]
    )
    .reset_index(
        drop=True
    )
)


table2.to_csv(
    TABLE2_FILE,
    index=False
)


# ============================================================
# TABLE 3
# FEATURE SELECTION STABILITY
# ============================================================

print(
    "Building Table 3..."
)


table3_columns = [

    "Method",

    "Mean_Selected_Features",
    "SD_Selected_Features",

    "Min_Selected_Features",
    "Max_Selected_Features",

    "Mean_Jaccard",
    "SD_Jaccard",
    "Median_Jaccard",

    "Min_Jaccard",
    "Max_Jaccard",

    "Features_Selected_All_10_Folds",

    "Features_Selected_At_Least_8_Folds",

    "Intersection_All_10_Folds",

    "Union_Across_10_Folds"
]


table3 = (
    stability_raw[
        table3_columns
    ]
    .copy()
)


table3.to_csv(
    TABLE3_FILE,
    index=False
)


# ============================================================
# TABLE 4
# CONVENTIONAL METHODS VS RF
# ============================================================

print(
    "Building Table 4..."
)


require_file(
    CONVENTIONAL_SUMMARY_FILE
)


conventional_raw = pd.read_csv(
    CONVENTIONAL_SUMMARY_FILE
)


coverage_map = {}


# ------------------------------------------------------------
# DUVAL COVERAGE
# ------------------------------------------------------------

require_file(
    DUVAL_SUMMARY_FILE
)


duval_summary = pd.read_csv(
    DUVAL_SUMMARY_FILE
)


coverage_map[
    "Duval Triangle 1"
] = float(
    duval_summary[
        "Coverage"
    ].iloc[0]
)


# ------------------------------------------------------------
# ROGERS COVERAGE
# ------------------------------------------------------------

require_file(
    ROGERS_SUMMARY_FILE
)


rogers_summary = pd.read_csv(
    ROGERS_SUMMARY_FILE
)


coverage_map[
    "Rogers Ratio Method"
] = float(
    rogers_summary[
        "Coverage"
    ].iloc[0]
)


# ------------------------------------------------------------
# IEC COVERAGE
# ------------------------------------------------------------

require_file(
    IEC_SUMMARY_FILE
)


iec_summary = pd.read_csv(
    IEC_SUMMARY_FILE
)


coverage_map[
    "IEC 60599"
] = float(
    iec_summary[
        "Coverage"
    ].iloc[0]
)


table4 = (
    conventional_raw
    .copy()
)


table4.insert(
    2,
    "Conventional_Coverage",
    table4[
        "Method"
    ]
    .map(
        coverage_map
    )
)


table4.to_csv(
    TABLE4_FILE,
    index=False
)


# ============================================================
# TABLE 5
# STATISTICAL SIGNIFICANCE
# ============================================================

print(
    "Building Table 5..."
)


require_file(
    SELECTOR_STATS_FILE
)


selector_stats = pd.read_csv(
    SELECTOR_STATS_FILE
)


selector_rf = (
    selector_stats[
        selector_stats[
            "Model"
        ]
        == "Random Forest"
        ]
    .copy()
)


statistical_rows = []


for _, row in (
        selector_rf
                .iterrows()
):

    statistical_rows.append({

        "Comparison_Group":
            "Feature representation / selector",

        "Comparison":
            (
                f"{row['Representation_A']} "
                f"vs {row['Representation_B']}"
            ),

        "Test":
            "Wilcoxon signed-rank",

        "Metric_Tested":
            "Fold-level Macro-F1",

        "N":
            row[
                "N_Folds"
            ],

        "Effect":
            row[
                "Mean_Difference_B_minus_A"
            ],

        "Effect_Definition":
            (
                "Mean Macro-F1 difference "
                "(B - A)"
            ),

        "Raw_p":
            row[
                "Wilcoxon_p"
            ],

        "Holm_Adjusted_p":
            row[
                "Wilcoxon_p_Holm"
            ],

        "Significant_After_Holm":
            row[
                "Wilcoxon_Significant_Holm"
            ]
    })


# ------------------------------------------------------------
# CONVENTIONAL MCNEMAR
# ------------------------------------------------------------

require_file(
    CONVENTIONAL_STATS_FILE
)


conventional_stats = pd.read_csv(
    CONVENTIONAL_STATS_FILE
)


accuracy_difference_map = {

    row[
        "Method"
    ]:
        row[
            "Accuracy_Difference_RF_minus_Conventional"
        ]

    for _, row
    in conventional_raw.iterrows()
}


for _, row in (
        conventional_stats
                .iterrows()
):

    method = (
        row[
            "Method"
        ]
    )


    statistical_rows.append({

        "Comparison_Group":
            "Conventional method vs ML",

        "Comparison":
            (
                f"{method} vs "
                "FeatureWiz + Random Forest"
            ),

        "Test":
            "Exact McNemar",

        "Metric_Tested":
            "Paired classification correctness",

        "N":
            row[
                "N"
            ],

        "Effect":
            accuracy_difference_map[
                method
            ],

        "Effect_Definition":
            (
                "Accuracy difference "
                "(RF - conventional)"
            ),

        "Raw_p":
            row[
                "McNemar_Exact_p"
            ],

        "Holm_Adjusted_p":
            row[
                "McNemar_p_Holm"
            ],

        "Significant_After_Holm":
            row[
                "Significant_After_Holm"
            ]
    })


table5 = pd.DataFrame(
    statistical_rows
)


table5.to_csv(
    TABLE5_FILE,
    index=False
)


# ============================================================
# TABLE 6
# FINAL FEATUREWIZ + RF PER-CLASS PERFORMANCE
# ============================================================

print(
    "Building Table 6..."
)


require_file(
    CLASS_REPORT_FILE
)


class_report = pd.read_csv(
    CLASS_REPORT_FILE
)


first_column = (
    class_report.columns[0]
)


class_report = (
    class_report
    .rename(
        columns={
            first_column:
                "Class"
        }
    )
)


target_classes = [
    "D1",
    "D2",
    "Normal",
    "PD",
    "T1",
    "T2",
    "T3"
]


table6 = (
    class_report[
        class_report[
            "Class"
        ]
        .isin(
            target_classes
        )
    ][
        [
            "Class",
            "precision",
            "recall",
            "f1-score",
            "support"
        ]
    ]
        .copy()
)


class_order = {

    value:
        index

    for index, value
    in enumerate(
        target_classes
    )
}


table6[
    "_Order"
] = (
    table6[
        "Class"
    ]
    .map(
        class_order
    )
)


table6 = (
    table6
    .sort_values(
        "_Order"
    )
    .drop(
        columns=[
            "_Order"
        ]
    )
    .reset_index(
        drop=True
    )
)


table6.to_csv(
    TABLE6_FILE,
    index=False
)


# ============================================================
# TABLE 7
# TOP GLOBAL SHAP FEATURES
# ============================================================

print(
    "Building Table 7..."
)


require_file(
    GLOBAL_SHAP_FILE
)


global_shap = pd.read_csv(
    GLOBAL_SHAP_FILE
)


if (
        "Global_Rank"
        not in global_shap.columns
):

    global_shap = (
        global_shap
        .sort_values(
            "Mean_Abs_SHAP_All_OOF",
            ascending=False
        )
        .reset_index(
            drop=True
        )
    )


    global_shap[
        "Global_Rank"
    ] = np.arange(
        1,
        len(
            global_shap
        ) + 1
    )


table7 = (
    global_shap[
        [
            "Global_Rank",
            "Feature",
            "Feature_Family",
            "Selected_Folds",
            "Selection_Frequency",
            "Mean_Abs_SHAP_All_OOF"
        ]
    ]
    .head(
        TOP_SHAP_FEATURES
    )
    .copy()
)


table7.to_csv(
    TABLE7_FILE,
    index=False
)


# ============================================================
# TABLE 8
# TOP 5 SHAP FEATURES BY CLASS
# ============================================================

print(
    "Building Table 8..."
)


require_file(
    CLASS_SHAP_FILE
)


class_shap = pd.read_csv(
    CLASS_SHAP_FILE
)


table8 = (

    class_shap[
        class_shap[
            "Class_Rank"
        ]
        <= 5
        ][
        [
            "Class",
            "Class_Rank",
            "Feature",
            "Feature_Family",
            "Mean_Abs_SHAP_All_OOF"
        ]
    ]
    .sort_values(
        [
            "Class",
            "Class_Rank"
        ]
    )
    .reset_index(
        drop=True
    )
)


table8.to_csv(
    TABLE8_FILE,
    index=False
)


# ============================================================
# VALIDATE IMPORTANT FINAL RESULTS
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "FINAL RESULT VALIDATION"
)

print(
    "=" * 90
)


rf_fw = (
    table1[
        (
                table1[
                    "Representation"
                ]
                == "A5 - FeatureWiz"
        )
        &
        (
                table1[
                    "Model"
                ]
                == "Random Forest"
        )
        ]
)


if len(
        rf_fw
) != 1:

    raise ValueError(
        "Could not identify exactly one "
        "FeatureWiz + Random Forest result."
    )


rf_fw_row = (
    rf_fw
    .iloc[0]
)


print(
    "Final model:"
)

print(
    "FeatureWiz + Random Forest"
)


print(
    f"Accuracy mean ± SD : "
    f"{rf_fw_row['Accuracy_Mean']:.4f} "
    f"± "
    f"{rf_fw_row['Accuracy_SD']:.4f}"
)


print(
    f"Macro-F1 mean ± SD : "
    f"{rf_fw_row['Macro_F1_Mean']:.4f} "
    f"± "
    f"{rf_fw_row['Macro_F1_SD']:.4f}"
)


print(
    f"Mean selected features: "
    f"{featurewiz_mean_features:.1f}"
)


# ============================================================
# PRINT TABLE 1
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "TABLE 1 - A1 TO A5 MODEL PERFORMANCE"
)

print(
    "=" * 90
)


print(
    table1[
        [
            "Representation",
            "Model",
            "Features",
            "Accuracy_Mean_SD",
            "Macro_F1_Mean_SD"
        ]
    ]
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TABLE 2
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "TABLE 2 - FEATUREWIZ VS MLJAR"
)

print(
    "=" * 90
)


print(
    table2[
        [
            "Model",
            "FeatureWiz_Macro_F1_Mean",
            "MLJAR_Macro_F1_Mean",
            "Macro_F1_Difference_FeatureWiz_minus_MLJAR"
        ]
    ]
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TABLE 3
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "TABLE 3 - FEATURE SELECTION STABILITY"
)

print(
    "=" * 90
)


print(
    table3[
        [
            "Method",
            "Mean_Selected_Features",
            "SD_Selected_Features",
            "Mean_Jaccard",
            "SD_Jaccard",
            "Features_Selected_All_10_Folds",
            "Union_Across_10_Folds"
        ]
    ]
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TABLE 4
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "TABLE 4 - CONVENTIONAL METHODS VS RANDOM FOREST"
)

print(
    "=" * 90
)


print(
    table4
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TABLE 5
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "TABLE 5 - STATISTICAL SIGNIFICANCE"
)

print(
    "=" * 90
)


print(
    table5
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TABLE 6
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "TABLE 6 - FINAL RF PER-CLASS PERFORMANCE"
)

print(
    "=" * 90
)


print(
    table6
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TABLE 7
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "TABLE 7 - TOP GLOBAL SHAP FEATURES"
)

print(
    "=" * 90
)


print(
    table7
    .round(6)
    .to_string(
        index=False
    )
)


# ============================================================
# WRITE TEXT SUMMARY
# ============================================================

with open(
        TEXT_SUMMARY_FILE,
        "w",
        encoding="utf-8"
) as file:

    file.write(
        "=" * 100
        + "\n"
    )

    file.write(
        "DGA FYP - FINAL RESULTS SUMMARY\n"
    )

    file.write(
        "=" * 100
        + "\n\n"
    )


    file.write(
        "FINAL MODEL\n"
    )

    file.write(
        "-" * 100
        + "\n"
    )

    file.write(
        "FeatureWiz + Random Forest\n"
    )

    file.write(
        f"Accuracy mean ± SD: "
        f"{rf_fw_row['Accuracy_Mean']:.4f} "
        f"± "
        f"{rf_fw_row['Accuracy_SD']:.4f}\n"
    )

    file.write(
        f"Macro-F1 mean ± SD: "
        f"{rf_fw_row['Macro_F1_Mean']:.4f} "
        f"± "
        f"{rf_fw_row['Macro_F1_SD']:.4f}\n"
    )

    file.write(
        f"Mean selected features: "
        f"{featurewiz_mean_features:.1f}\n\n"
    )


    sections = [

        (
            "TABLE 1 - A1 TO A5 MODEL PERFORMANCE",
            table1
        ),

        (
            "TABLE 2 - FEATUREWIZ VS MLJAR",
            table2
        ),

        (
            "TABLE 3 - FEATURE SELECTION STABILITY",
            table3
        ),

        (
            "TABLE 4 - CONVENTIONAL METHODS VS RF",
            table4
        ),

        (
            "TABLE 5 - STATISTICAL SIGNIFICANCE",
            table5
        ),

        (
            "TABLE 6 - FINAL RF PER-CLASS PERFORMANCE",
            table6
        ),

        (
            "TABLE 7 - TOP GLOBAL SHAP FEATURES",
            table7
        ),

        (
            "TABLE 8 - TOP SHAP FEATURES BY CLASS",
            table8
        )
    ]


    for title, dataframe in sections:

        file.write(
            "=" * 100
            + "\n"
        )

        file.write(
            title
            + "\n"
        )

        file.write(
            "=" * 100
            + "\n"
        )

        file.write(
            dataframe
            .round(6)
            .to_string(
                index=False
            )
        )

        file.write(
            "\n\n"
        )


# ============================================================
# OPTIONAL EXCEL WORKBOOK
# ============================================================

excel_created = False


try:

    import openpyxl


    with pd.ExcelWriter(
            EXCEL_FILE,
            engine="openpyxl"
    ) as writer:

        table1.to_excel(
            writer,
            sheet_name="A1-A5 Performance",
            index=False
        )

        table2.to_excel(
            writer,
            sheet_name="FeatureWiz vs MLJAR",
            index=False
        )

        table3.to_excel(
            writer,
            sheet_name="FS Stability",
            index=False
        )

        table4.to_excel(
            writer,
            sheet_name="Conventional vs RF",
            index=False
        )

        table5.to_excel(
            writer,
            sheet_name="Statistics",
            index=False
        )

        table6.to_excel(
            writer,
            sheet_name="Per-Class RF",
            index=False
        )

        table7.to_excel(
            writer,
            sheet_name="Global SHAP",
            index=False
        )

        table8.to_excel(
            writer,
            sheet_name="Class SHAP",
            index=False
        )


    excel_created = True


except ImportError:

    print(
        "\nNOTE:"
    )

    print(
        "openpyxl is not installed, so the "
        "optional Excel workbook was skipped."
    )

    print(
        "All CSV tables and the text summary "
        "were still generated successfully."
    )


# ============================================================
# SAVED FILES
# ============================================================

print(
    "\n" + "=" * 90
)

print(
    "SAVED FINAL RESULTS"
)

print(
    "=" * 90
)


saved_files = [

    TABLE1_FILE,
    TABLE2_FILE,
    TABLE3_FILE,
    TABLE4_FILE,
    TABLE5_FILE,
    TABLE6_FILE,
    TABLE7_FILE,
    TABLE8_FILE,
    TEXT_SUMMARY_FILE
]


if excel_created:

    saved_files.append(
        EXCEL_FILE
    )


for path in saved_files:

    print(
        path
    )


print(
    "\n" + "=" * 90
)

print(
    "FINAL RESULTS CONSOLIDATION COMPLETED"
)

print(
    "=" * 90
)