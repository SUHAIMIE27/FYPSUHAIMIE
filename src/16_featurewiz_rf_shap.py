from pathlib import Path
from itertools import combinations
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import shap

from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier


# ============================================================
# CONFIGURATION
# ============================================================

N_SPLITS = 10
RANDOM_STATE = 42

TOP_GLOBAL_FEATURES = 30
TOP_CLASS_FEATURES = 20
TOP_LOCAL_FEATURES = 15


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
        PROJECT_ROOT
        / "data"
        / "DGA_clean_combined_1962.csv"
)

OUTPUT_DIR = (
        PROJECT_ROOT
        / "outputs"
)

SHAP_OUTPUT_DIR = (
        OUTPUT_DIR
        / "SHAP_FeatureWiz_RF"
)

SHAP_OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


FEATURES_BY_FOLD_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_features_by_fold.csv"
)

OOF_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_RF_OOF_predictions.csv"
)


GLOBAL_IMPORTANCE_FILE = (
        SHAP_OUTPUT_DIR
        / "global_shap_importance.csv"
)

CLASS_IMPORTANCE_FILE = (
        SHAP_OUTPUT_DIR
        / "class_specific_shap_importance.csv"
)

FAMILY_IMPORTANCE_FILE = (
        SHAP_OUTPUT_DIR
        / "feature_family_shap_importance.csv"
)

LOCAL_CASES_FILE = (
        SHAP_OUTPUT_DIR
        / "local_shap_cases.csv"
)

LOCAL_CASE_SUMMARY_FILE = (
        SHAP_OUTPUT_DIR
        / "local_case_summary.csv"
)

FOLD_SUMMARY_FILE = (
        SHAP_OUTPUT_DIR
        / "shap_fold_summary.csv"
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
            dataframe[
                feature
            ].to_numpy(
                dtype=float
            )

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
        ].to_numpy(
            dtype=float
        )

        b = dataframe[
            feature_b
        ].to_numpy(
            dtype=float
        )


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
        ] = np.abs(
            a - b
        )


        generated[
            f"{feature_a}__DIV__{feature_b}"
        ] = safe_divide(
            a,
            b
        )


        generated[
            f"{feature_b}__DIV__{feature_a}"
        ] = safe_divide(
            b,
            a
        )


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
            [
                np.inf,
                -np.inf
            ],
            np.nan
        )
        .fillna(0)
    )


    return expanded


# ============================================================
# SHAP OUTPUT NORMALIZER
# ============================================================

def normalize_shap_values(
        shap_values,
        n_samples,
        n_features,
        n_classes
):

    # Older SHAP versions may return:
    # list[class] -> (samples, features)

    if isinstance(
            shap_values,
            list
    ):

        array = np.stack(
            shap_values,
            axis=2
        )

        return array


    array = np.asarray(
        shap_values
    )


    # Binary / single-output format
    if array.ndim == 2:

        return array[
            :,
            :,
            np.newaxis
        ]


    if array.ndim != 3:

        raise ValueError(
            "Unexpected SHAP output shape: "
            f"{array.shape}"
        )


    # Expected modern SHAP format:
    # samples x features x classes

    if array.shape == (
            n_samples,
            n_features,
            n_classes
    ):

        return array


    # classes x samples x features

    if array.shape == (
            n_classes,
            n_samples,
            n_features
    ):

        return np.transpose(
            array,
            (
                1,
                2,
                0
            )
        )


    # samples x classes x features

    if array.shape == (
            n_samples,
            n_classes,
            n_features
    ):

        return np.transpose(
            array,
            (
                0,
                2,
                1
            )
        )


    raise ValueError(
        "Unable to interpret SHAP array shape: "
        f"{array.shape}"
    )


# ============================================================
# FEATURE FAMILY
# ============================================================

def get_feature_family(
        feature
):

    raw_gases = {
        "H2_ppm",
        "CH4_ppm",
        "C2H6_ppm",
        "C2H4_ppm",
        "C2H2_ppm"
    }

    traditional_ratios = {
        "Ratio_CH4_H2",
        "Ratio_C2H2_C2H4",
        "Ratio_C2H4_C2H6"
    }

    gas_shares = {
        "H2_share",
        "CH4_share",
        "C2H6_share",
        "C2H4_share",
        "C2H2_share"
    }


    if feature in raw_gases:

        return "Raw gas"


    if feature in traditional_ratios:

        return "Traditional ratio"


    if feature == "Total_5Gas":

        return "Physical total"


    if feature in gas_shares:

        return "Gas share"


    if "__PLUS__" in feature:

        return "Addition"


    if "__ABSDIFF__" in feature:

        return "Absolute difference"


    if "__MINUS__" in feature:

        return "Directed subtraction"


    if "__DIV__" in feature:

        return "Safe ratio"


    if "__MUL__" in feature:

        return "Multiplication"


    return "Other"


# ============================================================
# LOAD DATA
# ============================================================

print(
    "=" * 80
)

print(
    "DGA FYP - CROSS-VALIDATED SHAP ANALYSIS"
)

print(
    "FEATUREWIZ + RANDOM FOREST"
)

print(
    "=" * 80
)


df = pd.read_csv(
    DATA_PATH
)


# ============================================================
# A3 PHYSICAL FEATURES
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]


# CO is unavailable.
# Total_5Gas is NOT standard TDCG.

df["Total_5Gas"] = (
    df[
        gas_columns
    ]
    .sum(
        axis=1
    )
)


safe_total = (
    df[
        "Total_5Gas"
    ]
    .replace(
        0,
        np.nan
    )
)


df["H2_share"] = (
        df["H2_ppm"]
        / safe_total
)

df["CH4_share"] = (
        df["CH4_ppm"]
        / safe_total
)

df["C2H6_share"] = (
        df["C2H6_ppm"]
        / safe_total
)

df["C2H4_share"] = (
        df["C2H4_ppm"]
        / safe_total
)

df["C2H2_share"] = (
        df["C2H2_ppm"]
        / safe_total
)


share_columns = [
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]


df[
    share_columns
] = (
    df[
        share_columns
    ]
    .replace(
        [
            np.inf,
            -np.inf
        ],
        np.nan
    )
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
        df[
            "Fault_Class"
        ]
    ),
    index=df.index,
    name="Fault_Class"
)


class_names = list(
    label_encoder.classes_
)


N_CLASSES = len(
    class_names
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
        "Missing file:\n"
        f"{FEATURES_BY_FOLD_FILE}"
    )


selected_df = pd.read_csv(
    FEATURES_BY_FOLD_FILE
)


if not {
    "Fold",
    "Feature"
}.issubset(
    selected_df.columns
):

    raise ValueError(
        "FeatureWiz file must contain "
        "'Fold' and 'Feature' columns."
    )


# ============================================================
# LOAD OOF DIAGNOSTICS
# ============================================================

if not OOF_FILE.exists():

    raise FileNotFoundError(
        "Missing file:\n"
        f"{OOF_FILE}"
    )


oof_df = pd.read_csv(
    OOF_FILE
)


# Ensure Correct is Boolean
if (
        oof_df[
            "Correct"
        ].dtype
        != bool
):

    oof_df[
        "Correct"
    ] = (
        oof_df[
            "Correct"
        ]
        .astype(str)
        .str.lower()
        .map({
            "true": True,
            "false": False
        })
    )


# ============================================================
# SELECT LOCAL CASES
# ============================================================

local_case_rows = []


# ------------------------------------------------------------
# 1. Highest-confidence correct prediction
# ------------------------------------------------------------

correct_cases = (
    oof_df[
        oof_df[
            "Correct"
        ]
    ]
)


if len(
        correct_cases
) > 0:

    row = (
        correct_cases
        .sort_values(
            "Prediction_Confidence",
            ascending=False
        )
        .iloc[0]
    )

    local_case_rows.append(
        (
            "Correct_High_Confidence",
            row
        )
    )


# ------------------------------------------------------------
# 2. Lowest-confidence / most uncertain prediction
# ------------------------------------------------------------

row = (
    oof_df
    .sort_values(
        "Prediction_Confidence",
        ascending=True
    )
    .iloc[0]
)


local_case_rows.append(
    (
        "Uncertain_Low_Confidence",
        row
    )
)


# ------------------------------------------------------------
# 3. Highest-confidence incorrect prediction
# ------------------------------------------------------------

incorrect_cases = (
    oof_df[
        ~oof_df[
            "Correct"
        ]
    ]
)


if len(
        incorrect_cases
) > 0:

    row = (
        incorrect_cases
        .sort_values(
            "Prediction_Confidence",
            ascending=False
        )
        .iloc[0]
    )

    local_case_rows.append(
        (
            "Wrong_High_Confidence",
            row
        )
    )


# ------------------------------------------------------------
# 4. Highest-confidence D2 -> D1 error
# ------------------------------------------------------------

d2_d1_cases = (
    oof_df[
        (
                oof_df[
                    "True_Class"
                ]
                == "D2"
        )
        &
        (
                oof_df[
                    "Predicted_Class"
                ]
                == "D1"
        )
        ]
)


if len(
        d2_d1_cases
) > 0:

    row = (
        d2_d1_cases
        .sort_values(
            "Prediction_Confidence",
            ascending=False
        )
        .iloc[0]
    )

    local_case_rows.append(
        (
            "D2_to_D1_High_Confidence",
            row
        )
    )


# ============================================================
# PRINT LOCAL CASES
# ============================================================

print(
    "\nLocal cases selected:"
)


for (
        case_type,
        row
) in local_case_rows:

    print(
        f"{case_type}: "
        f"Sample_ID={row['Sample_ID']}, "
        f"Fold={row['Fold']}, "
        f"True={row['True_Class']}, "
        f"Predicted={row['Predicted_Class']}, "
        f"Confidence="
        f"{row['Prediction_Confidence']:.4f}"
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
# GLOBAL SHAP STORAGE
# ============================================================

global_abs_sum = defaultdict(
    float
)

global_observed_count = defaultdict(
    int
)


class_abs_sum = {

    class_name:
        defaultdict(
            float
        )

    for class_name
    in class_names
}


class_observed_count = {

    class_name:
        defaultdict(
            int
        )

    for class_name
    in class_names
}


feature_selection_frequency = Counter()


fold_summary_records = []

local_records = []

local_summary_records = []


# ============================================================
# CROSS-VALIDATED SHAP LOOP
# ============================================================

for fold, (
        train_index,
        test_index
) in enumerate(
    outer_cv.split(
        X,
        y
    ),
    start=1
):

    print(
        "\n" + "=" * 80
    )

    print(
        f"SHAP FOLD "
        f"{fold}/{N_SPLITS}"
    )

    print(
        "=" * 80
    )


    # ========================================================
    # LOAD THIS FOLD'S FEATUREWIZ FEATURES
    # ========================================================

    selected_features = (
        selected_df[
            selected_df[
                "Fold"
            ]
            == fold
            ][
            "Feature"
        ]
        .tolist()
    )


    if len(
            selected_features
    ) == 0:

        raise ValueError(
            f"No selected features "
            f"for fold {fold}."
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
            f"Fold {fold}: selected features "
            "not found in A4."
        )


    print(
        "Selected features:",
        len(
            selected_features
        )
    )


    feature_selection_frequency.update(
        selected_features
    )


    # ========================================================
    # OUTER TRAIN / TEST DATA
    # ========================================================

    X_train = (
        X.iloc[
            train_index
        ][
            selected_features
        ]
        .copy()
    )


    X_test = (
        X.iloc[
            test_index
        ][
            selected_features
        ]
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
    # TRAIN SAME RANDOM FOREST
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


    # ========================================================
    # VERIFY AGAINST SAVED OOF DIAGNOSTICS
    # ========================================================

    predicted_labels = (
        label_encoder.inverse_transform(
            predictions
        )
    )


    saved_fold = (
        oof_df[
            oof_df[
                "Fold"
            ]
            == fold
            ]
        .set_index(
            "Row_Index"
        )
    )


    expected_labels = (
        saved_fold
        .loc[
            test_index,
            "Predicted_Class"
        ]
        .to_numpy()
    )


    if not np.array_equal(
            predicted_labels,
            expected_labels
    ):

        raise ValueError(
            f"Fold {fold}: RF predictions "
            "do not match saved diagnostics. "
            "Stop to avoid invalid SHAP analysis."
        )


    print(
        "OOF prediction verification: OK"
    )


    # ========================================================
    # TREE SHAP
    # ========================================================

    print(
        "Calculating SHAP values..."
    )


    explainer = shap.TreeExplainer(
        rf
    )


    raw_shap_values = (
        explainer.shap_values(
            X_test,
            check_additivity=False
        )
    )


    shap_values = normalize_shap_values(
        raw_shap_values,
        n_samples=len(
            X_test
        ),
        n_features=len(
            selected_features
        ),
        n_classes=N_CLASSES
    )


    print(
        "SHAP array shape:",
        shap_values.shape
    )


    # ========================================================
    # GLOBAL FEATURE IMPORTANCE
    # ========================================================

    for feature_index, feature in enumerate(
            selected_features
    ):

        feature_values = np.abs(
            shap_values[
                :,
                feature_index,
                :
            ]
        )


        global_abs_sum[
            feature
        ] += float(
            feature_values.sum()
        )


        global_observed_count[
            feature
        ] += (
                len(
                    X_test
                )
                * N_CLASSES
        )


    # ========================================================
    # CLASS-SPECIFIC IMPORTANCE
    # ========================================================

    for class_index, class_name in enumerate(
            class_names
    ):

        for feature_index, feature in enumerate(
                selected_features
        ):

            values = np.abs(
                shap_values[
                    :,
                    feature_index,
                    class_index
                ]
            )


            class_abs_sum[
                class_name
            ][
                feature
            ] += float(
                values.sum()
            )


            class_observed_count[
                class_name
            ][
                feature
            ] += len(
                X_test
            )


    # ========================================================
    # LOCAL CASES BELONGING TO THIS FOLD
    # ========================================================

    test_position = {

        original_index:
            position

        for position,
        original_index
        in enumerate(
            test_index
        )
    }


    for (
            case_type,
            case_row
    ) in local_case_rows:

        case_index = int(
            case_row[
                "Row_Index"
            ]
        )


        if case_index not in test_position:

            continue


        local_position = (
            test_position[
                case_index
            ]
        )


        true_class = str(
            case_row[
                "True_Class"
            ]
        )

        predicted_class = str(
            case_row[
                "Predicted_Class"
            ]
        )


        # Always explain predicted class.
        # For mistakes, also explain the true class.

        classes_to_explain = [
            predicted_class
        ]


        if (
                true_class
                != predicted_class
        ):

            classes_to_explain.append(
                true_class
            )


        for explained_class in classes_to_explain:

            explained_class_index = (
                class_names.index(
                    explained_class
                )
            )


            local_shap = (
                shap_values[
                    local_position,
                    :,
                    explained_class_index
                ]
            )


            local_feature_values = (
                X_test.iloc[
                    local_position
                ]
                .to_numpy(
                    dtype=float
                )
            )


            local_df = pd.DataFrame({

                "Feature":
                    selected_features,

                "Feature_Value":
                    local_feature_values,

                "SHAP_Value":
                    local_shap,

                "Abs_SHAP":
                    np.abs(
                        local_shap
                    )
            })


            local_df = (
                local_df
                .sort_values(
                    "Abs_SHAP",
                    ascending=False
                )
                .reset_index(
                    drop=True
                )
            )


            # Save top local features

            for rank, row_local in (
                    local_df
                            .head(
                        TOP_LOCAL_FEATURES
                    )
                            .iterrows()
            ):

                local_records.append({

                    "Case_Type":
                        case_type,

                    "Sample_ID":
                        case_row[
                            "Sample_ID"
                        ],

                    "Row_Index":
                        case_index,

                    "Fold":
                        fold,

                    "True_Class":
                        true_class,

                    "Predicted_Class":
                        predicted_class,

                    "Prediction_Confidence":
                        case_row[
                            "Prediction_Confidence"
                        ],

                    "Explained_Class":
                        explained_class,

                    "Rank":
                        rank + 1,

                    "Feature":
                        row_local[
                            "Feature"
                        ],

                    "Feature_Family":
                        get_feature_family(
                            row_local[
                                "Feature"
                            ]
                        ),

                    "Feature_Value":
                        row_local[
                            "Feature_Value"
                        ],

                    "SHAP_Value":
                        row_local[
                            "SHAP_Value"
                        ],

                    "Abs_SHAP":
                        row_local[
                            "Abs_SHAP"
                        ]
                })


            # ==================================================
            # LOCAL BAR PLOT
            # ==================================================

            plot_df = (
                local_df
                .head(
                    TOP_LOCAL_FEATURES
                )
                .sort_values(
                    "Abs_SHAP",
                    ascending=True
                )
            )


            fig, ax = plt.subplots(
                figsize=(
                    10,
                    7
                )
            )


            ax.barh(
                plot_df[
                    "Feature"
                ],
                plot_df[
                    "SHAP_Value"
                ]
            )


            ax.axvline(
                0,
                linewidth=1
            )


            ax.set_xlabel(
                "SHAP value"
            )


            ax.set_ylabel(
                "Feature"
            )


            ax.set_title(
                f"{case_type}\n"
                f"Sample {case_row['Sample_ID']} | "
                f"True={true_class} | "
                f"Predicted={predicted_class} | "
                f"Explaining={explained_class}"
            )


            fig.tight_layout()


            safe_case = (
                case_type
                .replace(
                    " ",
                    "_"
                )
            )


            plot_file = (
                    SHAP_OUTPUT_DIR
                    / (
                        f"local_{safe_case}"
                        f"_sample_{case_row['Sample_ID']}"
                        f"_class_{explained_class}.png"
                    )
            )


            fig.savefig(
                plot_file,
                dpi=300,
                bbox_inches="tight"
            )


            plt.close(
                fig
            )


            local_summary_records.append({

                "Case_Type":
                    case_type,

                "Sample_ID":
                    case_row[
                        "Sample_ID"
                    ],

                "Row_Index":
                    case_index,

                "Fold":
                    fold,

                "True_Class":
                    true_class,

                "Predicted_Class":
                    predicted_class,

                "Prediction_Confidence":
                    case_row[
                        "Prediction_Confidence"
                    ],

                "True_Class_Probability":
                    case_row[
                        "True_Class_Probability"
                    ],

                "Explained_Class":
                    explained_class,

                "Plot_File":
                    str(
                        plot_file
                    )
            })


    fold_summary_records.append({

        "Fold":
            fold,

        "Training_Samples":
            len(
                X_train
            ),

        "Test_Samples":
            len(
                X_test
            ),

        "Selected_Features":
            len(
                selected_features
            ),

        "SHAP_Shape":
            str(
                shap_values.shape
            )
    })


    print(
        f"Fold {fold} SHAP completed."
    )


# ============================================================
# GLOBAL SHAP IMPORTANCE
# ============================================================

TOTAL_GLOBAL_DENOMINATOR = (
        len(
            X
        )
        * N_CLASSES
)


global_rows = []


for feature in X.columns:

    total_abs = (
        global_abs_sum[
            feature
        ]
    )


    observed_count = (
        global_observed_count[
            feature
        ]
    )


    if observed_count > 0:

        when_selected = (
                total_abs
                / observed_count
        )

    else:

        when_selected = 0.0


    all_oof = (
            total_abs
            / TOTAL_GLOBAL_DENOMINATOR
    )


    selected_folds = (
        feature_selection_frequency[
            feature
        ]
    )


    global_rows.append({

        "Feature":
            feature,

        "Feature_Family":
            get_feature_family(
                feature
            ),

        "Selected_Folds":
            selected_folds,

        "Selection_Frequency":
            selected_folds
            / N_SPLITS,

        "Mean_Abs_SHAP_All_OOF":
            all_oof,

        "Mean_Abs_SHAP_When_Selected":
            when_selected
    })


global_df = pd.DataFrame(
    global_rows
)


global_df = (
    global_df
    .sort_values(
        "Mean_Abs_SHAP_All_OOF",
        ascending=False
    )
    .reset_index(
        drop=True
    )
)


global_df[
    "Global_Rank"
] = (
    np.arange(
        1,
        len(
            global_df
        ) + 1
    )
)


global_df.to_csv(
    GLOBAL_IMPORTANCE_FILE,
    index=False
)


# ============================================================
# CLASS-SPECIFIC SHAP IMPORTANCE
# ============================================================

class_rows = []


for class_name in class_names:

    for feature in X.columns:

        total_abs = (
            class_abs_sum[
                class_name
            ][
                feature
            ]
        )


        observed_count = (
            class_observed_count[
                class_name
            ][
                feature
            ]
        )


        if observed_count > 0:

            when_selected = (
                    total_abs
                    / observed_count
            )

        else:

            when_selected = 0.0


        all_oof = (
                total_abs
                / len(
            X
        )
        )


        class_rows.append({

            "Class":
                class_name,

            "Feature":
                feature,

            "Feature_Family":
                get_feature_family(
                    feature
                ),

            "Selected_Folds":
                feature_selection_frequency[
                    feature
                ],

            "Mean_Abs_SHAP_All_OOF":
                all_oof,

            "Mean_Abs_SHAP_When_Selected":
                when_selected
        })


class_df = pd.DataFrame(
    class_rows
)


class_df[
    "Class_Rank"
] = (
    class_df
    .groupby(
        "Class"
    )[
        "Mean_Abs_SHAP_All_OOF"
    ]
    .rank(
        method="first",
        ascending=False
    )
    .astype(int)
)


class_df = (
    class_df
    .sort_values(
        [
            "Class",
            "Class_Rank"
        ]
    )
)


class_df.to_csv(
    CLASS_IMPORTANCE_FILE,
    index=False
)


# ============================================================
# FEATURE FAMILY CONTRIBUTION
# ============================================================

family_df = (
    global_df
    .groupby(
        "Feature_Family",
        as_index=False
    )[
        "Mean_Abs_SHAP_All_OOF"
    ]
    .sum()
)


family_total = (
    family_df[
        "Mean_Abs_SHAP_All_OOF"
    ]
    .sum()
)


if family_total > 0:

    family_df[
        "Relative_Contribution"
    ] = (
            family_df[
                "Mean_Abs_SHAP_All_OOF"
            ]
            / family_total
    )

else:

    family_df[
        "Relative_Contribution"
    ] = 0.0


family_df = (
    family_df
    .sort_values(
        "Mean_Abs_SHAP_All_OOF",
        ascending=False
    )
    .reset_index(
        drop=True
    )
)


family_df.to_csv(
    FAMILY_IMPORTANCE_FILE,
    index=False
)


# ============================================================
# SAVE LOCAL CASE TABLES
# ============================================================

local_df_output = pd.DataFrame(
    local_records
)


local_df_output.to_csv(
    LOCAL_CASES_FILE,
    index=False
)


local_summary_df = pd.DataFrame(
    local_summary_records
)


local_summary_df.to_csv(
    LOCAL_CASE_SUMMARY_FILE,
    index=False
)


pd.DataFrame(
    fold_summary_records
).to_csv(
    FOLD_SUMMARY_FILE,
    index=False
)


# ============================================================
# GLOBAL TOP-30 PLOT
# ============================================================

plot_global = (
    global_df
    .head(
        TOP_GLOBAL_FEATURES
    )
    .sort_values(
        "Mean_Abs_SHAP_All_OOF",
        ascending=True
    )
)


fig, ax = plt.subplots(
    figsize=(
        11,
        10
    )
)


ax.barh(
    plot_global[
        "Feature"
    ],
    plot_global[
        "Mean_Abs_SHAP_All_OOF"
    ]
)


ax.set_xlabel(
    "Mean absolute SHAP value"
)


ax.set_ylabel(
    "Feature"
)


ax.set_title(
    "FeatureWiz + Random Forest\n"
    "Cross-Validated Global SHAP Importance"
)


fig.tight_layout()


GLOBAL_PLOT_FILE = (
        SHAP_OUTPUT_DIR
        / "global_shap_top30.png"
)


fig.savefig(
    GLOBAL_PLOT_FILE,
    dpi=300,
    bbox_inches="tight"
)


plt.close(
    fig
)


# ============================================================
# FAMILY CONTRIBUTION PLOT
# ============================================================

plot_family = (
    family_df
    .sort_values(
        "Relative_Contribution",
        ascending=True
    )
)


fig, ax = plt.subplots(
    figsize=(
        9,
        6
    )
)


ax.barh(
    plot_family[
        "Feature_Family"
    ],
    plot_family[
        "Relative_Contribution"
    ]
)


ax.set_xlabel(
    "Relative SHAP contribution"
)


ax.set_ylabel(
    "Feature family"
)


ax.set_title(
    "SHAP Contribution by Feature Family"
)


fig.tight_layout()


FAMILY_PLOT_FILE = (
        SHAP_OUTPUT_DIR
        / "feature_family_shap_contribution.png"
)


fig.savefig(
    FAMILY_PLOT_FILE,
    dpi=300,
    bbox_inches="tight"
)


plt.close(
    fig
)


# ============================================================
# CLASS-SPECIFIC HEATMAP
# ============================================================

top_heatmap_features = (
    global_df
    .head(
        TOP_CLASS_FEATURES
    )[
        "Feature"
    ]
    .tolist()
)


heatmap_data = np.zeros(
    (
        len(
            top_heatmap_features
        ),
        N_CLASSES
    )
)


for feature_index, feature in enumerate(
        top_heatmap_features
):

    for class_index, class_name in enumerate(
            class_names
    ):

        match = (
            class_df[
                (
                        class_df[
                            "Class"
                        ]
                        == class_name
                )
                &
                (
                        class_df[
                            "Feature"
                        ]
                        == feature
                )
                ]
        )


        if len(
                match
        ) == 1:

            heatmap_data[
                feature_index,
                class_index
            ] = (
                match[
                    "Mean_Abs_SHAP_All_OOF"
                ]
                .iloc[0]
            )


fig, ax = plt.subplots(
    figsize=(
        11,
        10
    )
)


image = ax.imshow(
    heatmap_data,
    aspect="auto"
)


ax.set_xticks(
    np.arange(
        N_CLASSES
    )
)


ax.set_xticklabels(
    class_names
)


ax.set_yticks(
    np.arange(
        len(
            top_heatmap_features
        )
    )
)


ax.set_yticklabels(
    top_heatmap_features
)


ax.set_xlabel(
    "Fault class"
)


ax.set_ylabel(
    "Feature"
)


ax.set_title(
    "Class-Specific Mean Absolute SHAP Values"
)


fig.colorbar(
    image,
    ax=ax,
    label="Mean absolute SHAP"
)


fig.tight_layout()


CLASS_HEATMAP_FILE = (
        SHAP_OUTPUT_DIR
        / "class_specific_shap_heatmap_top20.png"
)


fig.savefig(
    CLASS_HEATMAP_FILE,
    dpi=300,
    bbox_inches="tight"
)


plt.close(
    fig
)


# ============================================================
# PRINT GLOBAL RESULTS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "TOP 30 GLOBAL SHAP FEATURES"
)

print(
    "=" * 80
)


print(
    global_df[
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
        TOP_GLOBAL_FEATURES
    )
    .round(6)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT FAMILY CONTRIBUTIONS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "FEATURE FAMILY SHAP CONTRIBUTION"
)

print(
    "=" * 80
)


print(
    family_df
    .round(6)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TOP FEATURES BY CLASS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "TOP 10 SHAP FEATURES BY FAULT CLASS"
)

print(
    "=" * 80
)


for class_name in class_names:

    print(
        f"\n--- {class_name} ---"
    )


    print(
        class_df[
            class_df[
                "Class"
            ]
            == class_name
            ][
            [
                "Class_Rank",
                "Feature",
                "Mean_Abs_SHAP_All_OOF"
            ]
        ]
        .head(10)
        .round(6)
        .to_string(
            index=False
        )
    )


# ============================================================
# PRINT LOCAL CASE SUMMARY
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "LOCAL SHAP CASES"
)

print(
    "=" * 80
)


if len(
        local_summary_df
) > 0:

    print(
        local_summary_df[
            [
                "Case_Type",
                "Sample_ID",
                "Fold",
                "True_Class",
                "Predicted_Class",
                "Prediction_Confidence",
                "Explained_Class"
            ]
        ]
        .round(4)
        .to_string(
            index=False
        )
    )


# ============================================================
# SAVED FILES
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "SAVED SHAP OUTPUTS"
)

print(
    "=" * 80
)


print(
    GLOBAL_IMPORTANCE_FILE
)

print(
    CLASS_IMPORTANCE_FILE
)

print(
    FAMILY_IMPORTANCE_FILE
)

print(
    LOCAL_CASES_FILE
)

print(
    LOCAL_CASE_SUMMARY_FILE
)

print(
    FOLD_SUMMARY_FILE
)

print(
    GLOBAL_PLOT_FILE
)

print(
    FAMILY_PLOT_FILE
)

print(
    CLASS_HEATMAP_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "CROSS-VALIDATED SHAP ANALYSIS COMPLETED"
)

print(
    "=" * 80
)