from pathlib import Path
from itertools import combinations
from collections import Counter

import json
import shutil

import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import LabelEncoder, StandardScaler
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

from supervised.automl import AutoML


# ============================================================
# CONFIGURATION
# ============================================================

N_SPLITS = 10
RANDOM_STATE = 42

# Maximum budget MLJAR may use PER OUTER FOLD.
# Actual runtime can be much shorter.
MLJAR_TIME_LIMIT = 10000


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

MLJAR_WORK_DIR = (
        OUTPUT_DIR
        / "MLJAR_nested_cv_work"
)

MLJAR_WORK_DIR.mkdir(
    exist_ok=True
)


# ============================================================
# OUTPUT FILES
# ============================================================

CHECKPOINT_RESULTS_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_checkpoint.csv"
)

CHECKPOINT_FEATURES_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_features_checkpoint.csv"
)

FINAL_FOLD_RESULTS_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_fold_results.csv"
)

FINAL_RESULTS_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_results.csv"
)

FEATURE_STABILITY_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_feature_stability.csv"
)

FEATURES_BY_FOLD_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_features_by_fold.csv"
)

FEATURE_COUNT_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_feature_count_summary.csv"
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

        # Addition
        generated[
            f"{feature_a}__PLUS__{feature_b}"
        ] = (
                a + b
        )

        # Directed subtraction
        generated[
            f"{feature_a}__MINUS__{feature_b}"
        ] = (
                a - b
        )

        generated[
            f"{feature_b}__MINUS__{feature_a}"
        ] = (
                b - a
        )

        # Absolute difference
        generated[
            f"{feature_a}__ABSDIFF__{feature_b}"
        ] = (
            np.abs(
                a - b
            )
        )

        # Safe ratios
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

        # Multiplication
        generated[
            f"{feature_a}__MUL__{feature_b}"
        ] = (
                a * b
        )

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
# READ MLJAR DROP FEATURES
# ============================================================

def read_dropped_features(
        drop_file
):

    with open(
            drop_file,
            "r",
            encoding="utf-8"
    ) as file:

        data = json.load(
            file
        )

    if isinstance(
            data,
            list
    ):
        return data

    if isinstance(
            data,
            dict
    ):

        if (
                "drop_features"
                in data
        ):
            return data[
                "drop_features"
            ]

        if (
                "features"
                in data
        ):
            return data[
                "features"
            ]

    raise ValueError(
        "Unrecognized MLJAR "
        "drop_features.json format."
    )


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
# LOAD DATA
# ============================================================

df = pd.read_csv(
    DATA_PATH
)

print(
    "=" * 80
)

print(
    "DGA FYP - A5 MLJAR NESTED CROSS-VALIDATION"
)

print(
    "=" * 80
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


# CO is not available.
# Therefore Total_5Gas is NOT standard TDCG.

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


# ============================================================
# GAS CONTRIBUTION FEATURES
# ============================================================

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

    # Raw gases
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm",

    # Existing ratios
    "Ratio_CH4_H2",
    "Ratio_C2H2_C2H4",
    "Ratio_C2H4_C2H6",

    # Physical aggregate
    "Total_5Gas",

    # Gas contribution features
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]


# ============================================================
# CREATE A4 REPRESENTATION
# ============================================================

X = expand_features(
    df,
    base_features
)


# ============================================================
# ENCODE TARGET
# ============================================================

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


# ============================================================
# DATA CHECKS
# ============================================================

missing_count = (
    X.isnull()
    .sum()
    .sum()
)

infinite_count = (
    np.isinf(
        X.to_numpy(
            dtype=float
        )
    )
    .sum()
)


print(
    "\nSamples     :",
    X.shape[0]
)

print(
    "A4 features :",
    X.shape[1]
)

print(
    "Classes     :",
    list(
        label_encoder.classes_
    )
)

print(
    "Missing     :",
    missing_count
)

print(
    "Infinite    :",
    infinite_count
)


if missing_count != 0:

    raise ValueError(
        "Missing values detected "
        "in A4 feature matrix."
    )


if infinite_count != 0:

    raise ValueError(
        "Infinite values detected "
        "in A4 feature matrix."
    )


if X.shape[1] != 651:

    raise ValueError(
        f"Expected 651 A4 features, "
        f"but found {X.shape[1]}."
    )


# ============================================================
# OUTER 10-FOLD STRATIFIED CV
# ============================================================

outer_cv = StratifiedKFold(
    n_splits=N_SPLITS,
    shuffle=True,
    random_state=RANDOM_STATE
)


# ============================================================
# STORAGE
# ============================================================

fold_results = []

feature_records = []

selected_counts = []

feature_frequency = Counter()


# ============================================================
# OUTER CROSS-VALIDATION LOOP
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
        f"OUTER FOLD "
        f"{fold}/{N_SPLITS}"
    )

    print(
        "=" * 80
    )


    # ========================================================
    # OUTER TRAIN / TEST DATA
    # ========================================================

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


    print(
        "Training samples:",
        len(
            X_train
        )
    )

    print(
        "Test samples    :",
        len(
            X_test
        )
    )


    # ========================================================
    # FOLD-SPECIFIC MLJAR DIRECTORY
    # ========================================================

    fold_dir = (
            MLJAR_WORK_DIR
            / f"fold_{fold}"
    )


    if fold_dir.exists():

        print(
            "Removing previous "
            f"MLJAR fold_{fold} directory..."
        )

        shutil.rmtree(
            fold_dir
        )


    # ========================================================
    # MLJAR FEATURE SELECTION
    # ========================================================

    print(
        "\nRunning MLJAR feature selection "
        "on OUTER TRAINING FOLD ONLY..."
    )


    automl = AutoML(

        results_path=str(
            fold_dir
        ),

        ml_task=(
            "multiclass_classification"
        ),

        algorithms=[
            "Random Forest",
            "Extra Trees",
            "Xgboost",
            "LightGBM"
        ],

        # Enable MLJAR feature selection
        features_selection=True,

        # A4 expansion already performed.
        golden_features=False,

        # Do not add cluster features.
        kmeans_features=False,

        # Disable unrelated AutoML stages.
        train_ensemble=False,

        stack_models=False,

        start_random_models=1,

        hill_climbing_steps=0,

        top_models_to_improve=1,

        boost_on_errors=False,

        # Required for feature importance.
        explain_level=1,

        # --------------------------------------------
        # INTERNAL VALIDATION
        # --------------------------------------------
        #
        # This split occurs ONLY inside the current
        # outer training fold.
        #
        # The outer test fold remains completely
        # unseen by MLJAR.
        # --------------------------------------------

        validation_strategy={

            "validation_type":
                "split",

            "train_ratio":
                0.80,

            "shuffle":
                True,

            "stratify":
                True,

            "random_seed":
                RANDOM_STATE
        },

        eval_metric="logloss",

        random_state=RANDOM_STATE,

        total_time_limit=(
            MLJAR_TIME_LIMIT
        )
    )


    # ========================================================
    # FIT MLJAR ONLY ON OUTER TRAINING FOLD
    # ========================================================

    automl.fit(
        X_train,
        y_train
    )


    # ========================================================
    # READ MLJAR FEATURE SELECTION OUTPUT
    # ========================================================

    drop_file = (
            fold_dir
            / "drop_features.json"
    )


    if not drop_file.exists():

        raise FileNotFoundError(

            f"\nFold {fold}: "
            "MLJAR did not create "
            "drop_features.json.\n"

            "Feature selection was "
            "probably skipped or failed."
        )


    dropped_features = (
        read_dropped_features(
            drop_file
        )
    )


    # ========================================================
    # KEEP ONLY ORIGINAL A4 FEATURES
    # ========================================================

    dropped_original = [

        feature

        for feature
        in dropped_features

        if feature
           in X_train.columns
    ]


    selected_features = [

        feature

        for feature
        in X_train.columns

        if feature
           not in dropped_original
    ]


    selected_count = (
        len(
            selected_features
        )
    )


    if selected_count == 0:

        raise ValueError(
            f"Fold {fold}: "
            "MLJAR selected zero features."
        )


    selected_counts.append(
        selected_count
    )


    print(
        "\nFeatures before selection:",
        X_train.shape[1]
    )

    print(
        "Features dropped         :",
        len(
            dropped_original
        )
    )

    print(
        "Features selected        :",
        selected_count
    )


    # ========================================================
    # RECORD FEATURE STABILITY
    # ========================================================

    feature_frequency.update(
        selected_features
    )


    for feature in selected_features:

        feature_records.append({

            "Fold":
                fold,

            "Feature":
                feature
        })


    # ========================================================
    # SELECT SAME FEATURES IN TRAIN AND OUTER TEST
    # ========================================================

    X_train_selected = (
        X_train[
            selected_features
        ]
        .copy()
    )

    X_test_selected = (
        X_test[
            selected_features
        ]
        .copy()
    )


    print(
        "Selected train shape    :",
        X_train_selected.shape
    )

    print(
        "Selected test shape     :",
        X_test_selected.shape
    )


    # ========================================================
    # FIVE CLASSIFIERS
    # ========================================================

    models = (
        create_models()
    )


    for (
            model_name,
            model
    ) in models.items():

        print(
            f"\n  Evaluating "
            f"{model_name}..."
        )


        # --------------------------------------------
        # FIT ONLY ON OUTER TRAINING FOLD
        # --------------------------------------------

        model.fit(
            X_train_selected,
            y_train
        )


        # --------------------------------------------
        # PREDICT OUTER TEST FOLD
        # --------------------------------------------

        predictions = (
            model.predict(
                X_test_selected
            )
        )


        # --------------------------------------------
        # METRICS
        # --------------------------------------------

        accuracy = (
            accuracy_score(
                y_test,
                predictions
            )
        )


        macro_precision = (
            precision_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            )
        )


        macro_recall = (
            recall_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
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


        print(
            f"      Accuracy = "
            f"{accuracy:.4f}"
        )

        print(
            f"      Macro F1 = "
            f"{macro_f1:.4f}"
        )


        fold_results.append({

            "Fold":
                fold,

            "Model":
                model_name,

            "Selected_Features":
                selected_count,

            "Accuracy":
                accuracy,

            "Macro_Precision":
                macro_precision,

            "Macro_Recall":
                macro_recall,

            "Macro_F1":
                macro_f1
        })


    # ========================================================
    # CHECKPOINT AFTER EACH FOLD
    # ========================================================

    pd.DataFrame(
        fold_results
    ).to_csv(
        CHECKPOINT_RESULTS_FILE,
        index=False
    )


    pd.DataFrame(
        feature_records
    ).to_csv(
        CHECKPOINT_FEATURES_FILE,
        index=False
    )


    print(
        "\nCheckpoint saved "
        f"after fold {fold}."
    )


# ============================================================
# CONVERT FOLD RESULTS TO DATAFRAME
# ============================================================

fold_results_df = pd.DataFrame(
    fold_results
)


# ============================================================
# SAVE FINAL FOLD-LEVEL RESULTS
# ============================================================

fold_results_df.to_csv(
    FINAL_FOLD_RESULTS_FILE,
    index=False
)


# ============================================================
# MODEL PERFORMANCE SUMMARY
# ============================================================

summary_rows = []


for model_name in (
        fold_results_df[
            "Model"
        ].unique()
):

    model_data = (
        fold_results_df[
            fold_results_df[
                "Model"
            ]
            == model_name
            ]
    )


    summary_rows.append({

        "Model":
            model_name,

        "Accuracy_Mean":
            model_data[
                "Accuracy"
            ].mean(),

        "Accuracy_SD":
            model_data[
                "Accuracy"
            ].std(
                ddof=1
            ),

        "Macro_Precision_Mean":
            model_data[
                "Macro_Precision"
            ].mean(),

        "Macro_Precision_SD":
            model_data[
                "Macro_Precision"
            ].std(
                ddof=1
            ),

        "Macro_Recall_Mean":
            model_data[
                "Macro_Recall"
            ].mean(),

        "Macro_Recall_SD":
            model_data[
                "Macro_Recall"
            ].std(
                ddof=1
            ),

        "Macro_F1_Mean":
            model_data[
                "Macro_F1"
            ].mean(),

        "Macro_F1_SD":
            model_data[
                "Macro_F1"
            ].std(
                ddof=1
            )
    })


summary_df = pd.DataFrame(
    summary_rows
)


summary_df = (
    summary_df
    .sort_values(
        by="Macro_F1_Mean",
        ascending=False
    )
    .reset_index(
        drop=True
    )
)


summary_df.to_csv(
    FINAL_RESULTS_FILE,
    index=False
)


# ============================================================
# FEATURE STABILITY
# ============================================================

feature_stability_df = pd.DataFrame(

    [

        {

            "Feature":
                feature,

            "Selected_Folds":
                count,

            "Selection_Frequency":
                (
                        count
                        / N_SPLITS
                )

        }

        for (
        feature,
        count
    ) in (
        feature_frequency.items()
    )

    ]
)


feature_stability_df = (
    feature_stability_df
    .sort_values(
        by=[
            "Selected_Folds",
            "Feature"
        ],
        ascending=[
            False,
            True
        ]
    )
    .reset_index(
        drop=True
    )
)


feature_stability_df.to_csv(
    FEATURE_STABILITY_FILE,
    index=False
)


# ============================================================
# FEATURES SELECTED BY EACH FOLD
# ============================================================

features_by_fold_df = (
    pd.DataFrame(
        feature_records
    )
)

features_by_fold_df.to_csv(
    FEATURES_BY_FOLD_FILE,
    index=False
)


# ============================================================
# FEATURE COUNT SUMMARY
# ============================================================

feature_count_summary = pd.DataFrame([{

    "Mean_Selected":
        np.mean(
            selected_counts
        ),

    "SD_Selected":
        np.std(
            selected_counts,
            ddof=1
        ),

    "Minimum_Selected":
        np.min(
            selected_counts
        ),

    "Maximum_Selected":
        np.max(
            selected_counts
        ),

    "A4_Total_Features":
        X.shape[1]

}])


feature_count_summary.to_csv(
    FEATURE_COUNT_FILE,
    index=False
)


# ============================================================
# PRINT FEATURE-SELECTION SUMMARY
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "MLJAR FEATURE-SELECTION SUMMARY"
)

print(
    "=" * 80
)


print(
    "Selected features per fold:",
    selected_counts
)


print(
    f"Mean selected features : "
    f"{np.mean(selected_counts):.2f}"
)


print(
    f"SD selected features   : "
    f"{np.std(selected_counts, ddof=1):.2f}"
)


print(
    f"Minimum selected       : "
    f"{np.min(selected_counts)}"
)


print(
    f"Maximum selected       : "
    f"{np.max(selected_counts)}"
)


# ============================================================
# PRINT A5 MLJAR RESULTS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "A5 MLJAR RESULTS"
)

print(
    "=" * 80
)


print(

    summary_df[
        [
            "Model",
            "Accuracy_Mean",
            "Accuracy_SD",
            "Macro_F1_Mean",
            "Macro_F1_SD"
        ]
    ]
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# PRINT TOP STABLE FEATURES
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "TOP 30 STABLE MLJAR FEATURES"
)

print(
    "=" * 80
)


print(

    feature_stability_df
    .head(30)
    .to_string(
        index=False
    )
)


# ============================================================
# A4 VS A5 MLJAR
# ============================================================

a4_file = (
        OUTPUT_DIR
        / "A4_expanded_features_results.csv"
)


if a4_file.exists():

    a4_df = pd.read_csv(
        a4_file
    )


    a4_compare = (
        a4_df[
            [
                "Model",
                "Macro_F1_Mean",
                "Macro_F1_SD"
            ]
        ]
        .copy()
    )


    a4_compare.columns = [

        "Model",

        "A4_Macro_F1",

        "A4_SD"
    ]


    mljar_compare = (
        summary_df[
            [
                "Model",
                "Macro_F1_Mean",
                "Macro_F1_SD"
            ]
        ]
        .copy()
    )


    mljar_compare.columns = [

        "Model",

        "A5_MLJAR_Macro_F1",

        "A5_MLJAR_SD"
    ]


    a4_vs_mljar = (
        a4_compare
        .merge(
            mljar_compare,
            on="Model"
        )
    )


    a4_vs_mljar[
        "A5_MLJAR_minus_A4"
    ] = (

            a4_vs_mljar[
                "A5_MLJAR_Macro_F1"
            ]

            -

            a4_vs_mljar[
                "A4_Macro_F1"
            ]
    )


    a4_vs_mljar = (
        a4_vs_mljar
        .sort_values(
            by="A5_MLJAR_Macro_F1",
            ascending=False
        )
    )


    a4_vs_mljar_file = (
            OUTPUT_DIR
            / "A4_vs_A5_MLJAR.csv"
    )


    a4_vs_mljar.to_csv(
        a4_vs_mljar_file,
        index=False
    )


    print(
        "\n" + "=" * 80
    )

    print(
        "A4 VS A5 MLJAR"
    )

    print(
        "=" * 80
    )


    print(

        a4_vs_mljar
        .round(4)
        .to_string(
            index=False
        )
    )


# ============================================================
# FEATUREWIZ VS MLJAR
# ============================================================

featurewiz_file = (
        OUTPUT_DIR
        / "A5_FeatureWiz_results.csv"
)


if featurewiz_file.exists():

    featurewiz_df = pd.read_csv(
        featurewiz_file
    )


    fw_compare = (
        featurewiz_df[
            [
                "Model",
                "Macro_F1_Mean",
                "Macro_F1_SD"
            ]
        ]
        .copy()
    )


    fw_compare.columns = [

        "Model",

        "FeatureWiz_Macro_F1",

        "FeatureWiz_SD"
    ]


    mljar_compare = (
        summary_df[
            [
                "Model",
                "Macro_F1_Mean",
                "Macro_F1_SD"
            ]
        ]
        .copy()
    )


    mljar_compare.columns = [

        "Model",

        "MLJAR_Macro_F1",

        "MLJAR_SD"
    ]


    selector_comparison = (
        fw_compare
        .merge(
            mljar_compare,
            on="Model"
        )
    )


    selector_comparison[
        "MLJAR_minus_FeatureWiz"
    ] = (

            selector_comparison[
                "MLJAR_Macro_F1"
            ]

            -

            selector_comparison[
                "FeatureWiz_Macro_F1"
            ]
    )


    selector_comparison = (
        selector_comparison
        .sort_values(
            by="MLJAR_Macro_F1",
            ascending=False
        )
    )


    selector_comparison_file = (
            OUTPUT_DIR
            / "A5_FeatureWiz_vs_MLJAR.csv"
    )


    selector_comparison.to_csv(
        selector_comparison_file,
        index=False
    )


    print(
        "\n" + "=" * 80
    )

    print(
        "FEATUREWIZ VS MLJAR"
    )

    print(
        "=" * 80
    )


    print(

        selector_comparison
        .round(4)
        .to_string(
            index=False
        )
    )


# ============================================================
# FINAL SAVED FILES
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "SAVED OUTPUT FILES"
)

print(
    "=" * 80
)


print(
    FINAL_RESULTS_FILE
)

print(
    FINAL_FOLD_RESULTS_FILE
)

print(
    FEATURE_STABILITY_FILE
)

print(
    FEATURES_BY_FOLD_FILE
)

print(
    FEATURE_COUNT_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "A5 MLJAR NESTED CV COMPLETED"
)

print(
    "=" * 80
)