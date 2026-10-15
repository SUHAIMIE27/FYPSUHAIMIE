from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd

from scipy.stats import (
    ttest_rel,
    wilcoxon
)

from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.pipeline import Pipeline

from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier

from sklearn.metrics import f1_score


# ============================================================
# CONFIGURATION
# ============================================================

N_SPLITS = 10
RANDOM_STATE = 42
ALPHA = 0.05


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

OUTPUT_DIR.mkdir(
    exist_ok=True
)


FEATUREWIZ_FOLD_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_fold_results.csv"
)

MLJAR_FOLD_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_fold_results.csv"
)

A4_FOLD_FILE = (
        OUTPUT_DIR
        / "A4_fold_results_for_statistics.csv"
)

STATISTICS_FILE = (
        OUTPUT_DIR
        / "A4_FeatureWiz_MLJAR_statistical_comparison.csv"
)

RF_STATISTICS_FILE = (
        OUTPUT_DIR
        / "RF_statistical_comparison.csv"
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
# MODEL FACTORY
# ============================================================

def create_models():

    return {

        "Random Forest":
            RandomForestClassifier(
                n_estimators=300,
                random_state=RANDOM_STATE,
                n_jobs=-1
            ),

        "SVM-RBF":
            Pipeline([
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

        "Decision Tree":
            DecisionTreeClassifier(
                random_state=RANDOM_STATE
            ),

        "kNN":
            Pipeline([
                (
                    "scaler",
                    StandardScaler()
                ),
                (
                    "model",
                    KNeighborsClassifier()
                )
            ]),

        "MLP":
            Pipeline([
                (
                    "scaler",
                    StandardScaler()
                ),
                (
                    "model",
                    MLPClassifier(
                        hidden_layer_sizes=(100,),
                        max_iter=3000,
                        random_state=RANDOM_STATE
                    )
                )
            ])
    }


# ============================================================
# HOLM MULTIPLE-COMPARISON CORRECTION
# ============================================================

def holm_adjust(
        p_values
):

    p_values = np.asarray(
        p_values,
        dtype=float
    )

    n = len(
        p_values
    )

    order = np.argsort(
        p_values
    )

    adjusted = np.empty(
        n,
        dtype=float
    )

    running_max = 0.0

    for rank, index in enumerate(
            order
    ):

        multiplier = (
                n - rank
        )

        corrected = (
                p_values[index]
                * multiplier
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
# STATISTICAL TEST FUNCTION
# ============================================================

def paired_comparison(
        values_a,
        values_b
):

    values_a = np.asarray(
        values_a,
        dtype=float
    )

    values_b = np.asarray(
        values_b,
        dtype=float
    )

    differences = (
            values_b
            - values_a
    )

    mean_a = np.mean(
        values_a
    )

    mean_b = np.mean(
        values_b
    )

    mean_difference = (
        np.mean(
            differences
        )
    )

    sd_difference = (
        np.std(
            differences,
            ddof=1
        )
    )

    # Cohen's dz for paired observations
    if sd_difference > 0:

        cohens_dz = (
                mean_difference
                / sd_difference
        )

    else:

        cohens_dz = np.nan


    # ========================================================
    # PAIRED T-TEST
    # ========================================================

    t_result = ttest_rel(
        values_b,
        values_a
    )

    t_statistic = (
        float(
            t_result.statistic
        )
    )

    t_p_value = (
        float(
            t_result.pvalue
        )
    )


    # ========================================================
    # WILCOXON SIGNED-RANK TEST
    # ========================================================

    try:

        if np.allclose(
                differences,
                0
        ):

            wilcoxon_statistic = 0.0
            wilcoxon_p_value = 1.0

        else:

            w_result = wilcoxon(
                values_b,
                values_a,
                alternative="two-sided",
                zero_method="wilcox"
            )

            wilcoxon_statistic = (
                float(
                    w_result.statistic
                )
            )

            wilcoxon_p_value = (
                float(
                    w_result.pvalue
                )
            )

    except ValueError:

        wilcoxon_statistic = np.nan
        wilcoxon_p_value = np.nan


    return {

        "Mean_A":
            mean_a,

        "Mean_B":
            mean_b,

        "Mean_Difference_B_minus_A":
            mean_difference,

        "SD_Difference":
            sd_difference,

        "Cohens_dz":
            cohens_dz,

        "Paired_t_Statistic":
            t_statistic,

        "Paired_t_p":
            t_p_value,

        "Wilcoxon_Statistic":
            wilcoxon_statistic,

        "Wilcoxon_p":
            wilcoxon_p_value
    }


# ============================================================
# LOAD DATA
# ============================================================

print(
    "=" * 80
)

print(
    "DGA FYP - STATISTICAL COMPARISON"
)

print(
    "=" * 80
)


df = pd.read_csv(
    DATA_PATH
)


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


label_encoder = (
    LabelEncoder()
)


y = pd.Series(
    label_encoder.fit_transform(
        df[
            "Fault_Class"
        ]
    ),
    index=df.index,
    name="Fault_Class"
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
# RECOMPUTE A4 FOLD-LEVEL RESULTS
# ============================================================

print(
    "\nRecomputing A4 fold-level Macro-F1 values..."
)


outer_cv = StratifiedKFold(
    n_splits=N_SPLITS,
    shuffle=True,
    random_state=RANDOM_STATE
)


a4_fold_results = []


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
        f"  A4 fold "
        f"{fold}/{N_SPLITS}"
    )


    X_train = (
        X.iloc[
            train_index
        ]
        .copy()
    )

    X_test = (
        X.iloc[
            test_index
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


    models = create_models()


    for (
            model_name,
            model
    ) in models.items():

        model.fit(
            X_train,
            y_train
        )

        predictions = (
            model.predict(
                X_test
            )
        )

        macro_f1 = (
            f1_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            )
        )


        a4_fold_results.append({

            "Fold":
                fold,

            "Model":
                model_name,

            "Macro_F1":
                macro_f1
        })


a4_df = pd.DataFrame(
    a4_fold_results
)


a4_df.to_csv(
    A4_FOLD_FILE,
    index=False
)


# ============================================================
# LOAD FEATUREWIZ AND MLJAR FOLD RESULTS
# ============================================================

if not FEATUREWIZ_FOLD_FILE.exists():

    raise FileNotFoundError(
        "Missing "
        "A5_FeatureWiz_fold_results.csv"
    )


if not MLJAR_FOLD_FILE.exists():

    raise FileNotFoundError(
        "Missing "
        "A5_MLJAR_fold_results.csv"
    )


featurewiz_df = pd.read_csv(
    FEATUREWIZ_FOLD_FILE
)


mljar_df = pd.read_csv(
    MLJAR_FOLD_FILE
)


# ============================================================
# STANDARDIZE COLUMN NAMES
# ============================================================

featurewiz_df = (
    featurewiz_df[
        [
            "Fold",
            "Model",
            "Macro_F1"
        ]
    ]
    .copy()
)


mljar_df = (
    mljar_df[
        [
            "Fold",
            "Model",
            "Macro_F1"
        ]
    ]
    .copy()
)


a4_df = (
    a4_df[
        [
            "Fold",
            "Model",
            "Macro_F1"
        ]
    ]
    .copy()
)


# ============================================================
# LABEL REPRESENTATIONS
# ============================================================

a4_df[
    "Representation"
] = "A4"


featurewiz_df[
    "Representation"
] = "FeatureWiz"


mljar_df[
    "Representation"
] = "MLJAR"


all_results = pd.concat(
    [
        a4_df,
        featurewiz_df,
        mljar_df
    ],
    ignore_index=True
)


# ============================================================
# CHECK COUNTS
# ============================================================

print(
    "\nFold counts:"
)

print(
    all_results
    .groupby(
        [
            "Representation",
            "Model"
        ]
    )
    .size()
)


# ============================================================
# PAIRWISE COMPARISONS
# ============================================================

comparisons = [

    (
        "A4",
        "FeatureWiz"
    ),

    (
        "A4",
        "MLJAR"
    ),

    (
        "FeatureWiz",
        "MLJAR"
    )
]


models = [
    "Random Forest",
    "SVM-RBF",
    "Decision Tree",
    "kNN",
    "MLP"
]


statistics_rows = []


for model_name in models:

    model_data = (
        all_results[
            all_results[
                "Model"
            ]
            == model_name
            ]
    )


    pivot = (
        model_data
        .pivot(
            index="Fold",
            columns="Representation",
            values="Macro_F1"
        )
        .sort_index()
    )


    if len(
            pivot
    ) != N_SPLITS:

        raise ValueError(
            f"{model_name}: expected "
            f"{N_SPLITS} aligned folds, "
            f"found {len(pivot)}."
        )


    for (
            representation_a,
            representation_b
    ) in comparisons:

        if (
                representation_a
                not in pivot.columns
                or representation_b
                not in pivot.columns
        ):

            raise ValueError(
                f"Missing representation "
                f"for {model_name}: "
                f"{representation_a} or "
                f"{representation_b}"
            )


        values_a = (
            pivot[
                representation_a
            ]
            .to_numpy()
        )


        values_b = (
            pivot[
                representation_b
            ]
            .to_numpy()
        )


        result = paired_comparison(
            values_a,
            values_b
        )


        result[
            "Model"
        ] = model_name

        result[
            "Representation_A"
        ] = representation_a

        result[
            "Representation_B"
        ] = representation_b

        result[
            "N_Folds"
        ] = N_SPLITS


        statistics_rows.append(
            result
        )


statistics_df = pd.DataFrame(
    statistics_rows
)


# ============================================================
# HOLM CORRECTION
# ============================================================

statistics_df[
    "Paired_t_p_Holm"
] = holm_adjust(
    statistics_df[
        "Paired_t_p"
    ].to_numpy()
)


wilcoxon_p_values = (
    statistics_df[
        "Wilcoxon_p"
    ]
    .fillna(1.0)
    .to_numpy()
)


statistics_df[
    "Wilcoxon_p_Holm"
] = holm_adjust(
    wilcoxon_p_values
)


# ============================================================
# SIGNIFICANCE FLAGS
# ============================================================

statistics_df[
    "Wilcoxon_Significant_Holm"
] = (
        statistics_df[
            "Wilcoxon_p_Holm"
        ]
        < ALPHA
)


statistics_df[
    "Paired_t_Significant_Holm"
] = (
        statistics_df[
            "Paired_t_p_Holm"
        ]
        < ALPHA
)


# ============================================================
# REORDER COLUMNS
# ============================================================

statistics_df = statistics_df[

    [
        "Model",
        "Representation_A",
        "Representation_B",
        "N_Folds",

        "Mean_A",
        "Mean_B",

        "Mean_Difference_B_minus_A",
        "SD_Difference",

        "Cohens_dz",

        "Paired_t_Statistic",
        "Paired_t_p",
        "Paired_t_p_Holm",
        "Paired_t_Significant_Holm",

        "Wilcoxon_Statistic",
        "Wilcoxon_p",
        "Wilcoxon_p_Holm",
        "Wilcoxon_Significant_Holm"
    ]
]


# ============================================================
# SAVE FULL RESULTS
# ============================================================

statistics_df.to_csv(
    STATISTICS_FILE,
    index=False
)


# ============================================================
# RANDOM FOREST ONLY
# ============================================================

rf_statistics_df = (
    statistics_df[
        statistics_df[
            "Model"
        ]
        == "Random Forest"
        ]
    .copy()
)


rf_statistics_df.to_csv(
    RF_STATISTICS_FILE,
    index=False
)


# ============================================================
# PRINT RANDOM FOREST RESULTS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "RANDOM FOREST PAIRED STATISTICAL COMPARISON"
)

print(
    "=" * 80
)


rf_display_columns = [

    "Representation_A",
    "Representation_B",

    "Mean_A",
    "Mean_B",

    "Mean_Difference_B_minus_A",

    "Cohens_dz",

    "Wilcoxon_p",
    "Wilcoxon_p_Holm"
]


print(

    rf_statistics_df[
        rf_display_columns
    ]
    .round(6)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT ALL MODEL RESULTS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "ALL MODEL COMPARISONS"
)

print(
    "=" * 80
)


display_columns = [

    "Model",

    "Representation_A",
    "Representation_B",

    "Mean_Difference_B_minus_A",

    "Paired_t_p_Holm",

    "Wilcoxon_p_Holm"
]


print(

    statistics_df[
        display_columns
    ]
    .round(6)
    .to_string(
        index=False
    )
)


# ============================================================
# INTERPRETATION GUIDE
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "INTERPRETATION"
)

print(
    "=" * 80
)


print(
    "Primary test: Wilcoxon signed-rank "
    "test on the same 10 outer folds."
)

print(
    "Holm-adjusted p < 0.05 indicates "
    "statistical significance after "
    "multiple-comparison correction."
)

print(
    "Positive B-minus-A means "
    "Representation B achieved higher "
    "Macro-F1 than Representation A."
)

print(
    "Cohen's dz describes the standardized "
    "paired effect size."
)


# ============================================================
# SAVED FILES
# ============================================================

print(
    "\nSaved:"
)

print(
    A4_FOLD_FILE
)

print(
    STATISTICS_FILE
)

print(
    RF_STATISTICS_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "STATISTICAL COMPARISON COMPLETED"
)

print(
    "=" * 80
)