from pathlib import Path
from itertools import combinations

import json
import shutil

import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

from supervised.automl import AutoML


# ============================================================
# 1. PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
        PROJECT_ROOT
        / "data"
        / "DGA_clean_combined_1962.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

MLJAR_RESULTS_DIR = (
        OUTPUT_DIR
        / "MLJAR_smoke_test"
)


# ============================================================
# 2. SAFE DIVISION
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
# 3. MATHEMATICAL FEATURE EXPANSION
# ============================================================

def expand_features(dataframe, features):

    generated = {
        feature: dataframe[feature].to_numpy(dtype=float)
        for feature in features
    }

    for feature_a, feature_b in combinations(features, 2):

        a = dataframe[feature_a].to_numpy(dtype=float)
        b = dataframe[feature_b].to_numpy(dtype=float)

        # Addition
        generated[
            f"{feature_a}__PLUS__{feature_b}"
        ] = a + b

        # Directed subtraction
        generated[
            f"{feature_a}__MINUS__{feature_b}"
        ] = a - b

        generated[
            f"{feature_b}__MINUS__{feature_a}"
        ] = b - a

        # Absolute difference
        generated[
            f"{feature_a}__ABSDIFF__{feature_b}"
        ] = np.abs(a - b)

        # Safe ratios
        generated[
            f"{feature_a}__DIV__{feature_b}"
        ] = safe_divide(a, b)

        generated[
            f"{feature_b}__DIV__{feature_a}"
        ] = safe_divide(b, a)

        # Multiplication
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
# 4. LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 80)
print("DGA FYP - MLJAR FEATURE SELECTION SMOKE TEST")
print("=" * 80)


# ============================================================
# 5. RECREATE A3 PHYSICAL FEATURES
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

# CO is unavailable.
# Therefore this is Total_5Gas, NOT standard TDCG.
df["Total_5Gas"] = df[gas_columns].sum(axis=1)

safe_total = df["Total_5Gas"].replace(
    0,
    np.nan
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
# 6. A3 BASE FEATURES
# ============================================================

base_features = [

    # Raw gases
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm",

    # Existing DGA ratios
    "Ratio_CH4_H2",
    "Ratio_C2H2_C2H4",
    "Ratio_C2H4_C2H6",

    # A3 physical features
    "Total_5Gas",
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]


# ============================================================
# 7. CREATE A4 REPRESENTATION
# ============================================================

X = expand_features(
    df,
    base_features
)


# ============================================================
# 8. TARGET
# ============================================================

label_encoder = LabelEncoder()

y = pd.Series(
    label_encoder.fit_transform(
        df["Fault_Class"]
    ),
    index=df.index,
    name="Fault_Class"
)


# ============================================================
# 9. DATA CHECKS
# ============================================================

print(
    "\nSamples                  :",
    X.shape[0]
)

print(
    "A4 features              :",
    X.shape[1]
)

print(
    "Classes                  :",
    list(label_encoder.classes_)
)

missing_count = (
    X.isnull()
    .sum()
    .sum()
)

infinite_count = np.isinf(
    X.to_numpy(dtype=float)
).sum()

print(
    "Missing values in X      :",
    missing_count
)

print(
    "Infinite values in X     :",
    infinite_count
)

if missing_count != 0:
    raise ValueError(
        "Missing values found in A4 features."
    )

if infinite_count != 0:
    raise ValueError(
        "Infinite values found in A4 features."
    )


# ============================================================
# 10. ONE STRATIFIED TRAIN / TEST SPLIT
# ============================================================

# This 80/20 split is ONLY a smoke test.
# It is NOT the final FYP evaluation.

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print(
    "\nTraining samples:",
    len(X_train)
)

print(
    "Test samples    :",
    len(X_test)
)


# ============================================================
# 11. REMOVE OLD MLJAR SMOKE TEST
# ============================================================

if MLJAR_RESULTS_DIR.exists():

    print(
        "\nRemoving previous MLJAR smoke-test folder..."
    )

    shutil.rmtree(
        MLJAR_RESULTS_DIR
    )


# ============================================================
# 12. MLJAR FEATURE SELECTION
# ============================================================

print(
    "\nRunning MLJAR on TRAINING DATA ONLY..."
)

print(
    "This is a technical smoke test."
)

print(
    "It can take a considerable amount of time.\n"
)


automl = AutoML(

    results_path=str(
        MLJAR_RESULTS_DIR
    ),

    # Multiclass transformer fault classification
    ml_task="multiclass_classification",

    # Keep same MLJAR model family used for
    # feature-selection discovery
    algorithms=[
        "Random Forest",
        "Extra Trees",
        "Xgboost",
        "LightGBM"
    ],

    # ========================================================
    # FEATURE SELECTION
    # ========================================================

    features_selection=True,

    # We already generated A4 features ourselves.
    golden_features=False,

    # No additional clustering features.
    kmeans_features=False,

    # ========================================================
    # DISABLE UNRELATED AUTOML STAGES
    # ========================================================

    train_ensemble=False,

    stack_models=False,

    start_random_models=1,

    hill_climbing_steps=0,

    top_models_to_improve=1,

    boost_on_errors=False,

    # Needed for permutation importance
    explain_level=1,

    # ========================================================
    # INTERNAL VALIDATION
    # ========================================================
    #
    # IMPORTANT:
    # MLJAR sees ONLY X_train here.
    #
    # We use an internal split instead of 3-fold CV
    # for this smoke test because the previous version
    # was too computationally expensive.
    # ========================================================

    validation_strategy={
        "validation_type": "split",
        "train_ratio": 0.80,
        "shuffle": True,
        "stratify": True,
        "random_seed": 42
    },

    eval_metric="logloss",

    random_state=42,

    # Previous 3600-second limit caused MLJAR
    # to skip feature selection.
    #
    # This is a maximum permitted budget,
    # not necessarily the actual runtime.
    total_time_limit=10000
)


# ============================================================
# 13. FIT MLJAR ON TRAINING DATA ONLY
# ============================================================

automl.fit(
    X_train,
    y_train
)


# ============================================================
# 14. FIND DROP_FEATURES.JSON
# ============================================================

drop_file = (
        MLJAR_RESULTS_DIR
        / "drop_features.json"
)

print(
    "\nLooking for MLJAR feature-selection output:"
)

print(
    drop_file
)


if not drop_file.exists():

    raise FileNotFoundError(

        "\nMLJAR completed but drop_features.json "
        "was not created.\n\n"

        "This means feature selection was probably "
        "skipped or did not complete.\n\n"

        "Look above for messages containing:\n"
        "  insert_random_feature\n"
        "  features_selection\n"
        "  Not enough time\n\n"

        "Send the terminal output if this occurs."
    )


# ============================================================
# 15. LOAD MLJAR DROPPED FEATURES
# ============================================================

with open(
        drop_file,
        "r",
        encoding="utf-8"
) as file:

    dropped_data = json.load(
        file
    )


# ============================================================
# 16. HANDLE POSSIBLE JSON FORMATS
# ============================================================

if isinstance(
        dropped_data,
        list
):

    dropped_features = (
        dropped_data
    )


elif isinstance(
        dropped_data,
        dict
):

    if "drop_features" in dropped_data:

        dropped_features = (
            dropped_data[
                "drop_features"
            ]
        )

    elif "features" in dropped_data:

        dropped_features = (
            dropped_data[
                "features"
            ]
        )

    else:

        print(
            "\nContents of drop_features.json:"
        )

        print(
            dropped_data
        )

        raise ValueError(
            "MLJAR drop_features.json structure "
            "was not recognized."
        )


else:

    raise ValueError(
        "Unexpected data structure in "
        "drop_features.json."
    )


# ============================================================
# 17. FILTER TO ORIGINAL A4 FEATURES
# ============================================================

# MLJAR can add an artificial random feature internally.
# Ignore anything that is not one of our original 651 features.

dropped_original_features = [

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
       not in dropped_original_features
]


# ============================================================
# 18. SAFETY CHECK
# ============================================================

if len(selected_features) == 0:

    raise ValueError(
        "MLJAR selected zero original features."
    )


# ============================================================
# 19. APPLY SELECTED FEATURES
# ============================================================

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


# ============================================================
# 20. FEATURE-SELECTION RESULTS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "MLJAR FEATURE-SELECTION RESULT"
)

print(
    "=" * 80
)

print(
    "Features before selection :",
    X_train.shape[1]
)

print(
    "Features dropped          :",
    len(dropped_original_features)
)

print(
    "Features selected         :",
    len(selected_features)
)

print(
    "Training selected shape   :",
    X_train_selected.shape
)

print(
    "Test selected shape       :",
    X_test_selected.shape
)


# ============================================================
# 21. QUICK RANDOM FOREST TEST
# ============================================================

print(
    "\nRunning quick Random Forest check..."
)

rf = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    n_jobs=-1
)

rf.fit(
    X_train_selected,
    y_train
)

predictions = rf.predict(
    X_test_selected
)


accuracy = accuracy_score(
    y_test,
    predictions
)

macro_f1 = f1_score(
    y_test,
    predictions,
    average="macro",
    zero_division=0
)


print(
    "\nQuick RF check:"
)

print(
    f"Accuracy : {accuracy:.4f}"
)

print(
    f"Macro F1 : {macro_f1:.4f}"
)


# ============================================================
# 22. SAVE SELECTED FEATURES
# ============================================================

selected_output = (
        OUTPUT_DIR
        / "MLJAR_smoke_test_selected_features.csv"
)

pd.DataFrame({

    "Selected_Feature":
        selected_features

}).to_csv(
    selected_output,
    index=False
)


# ============================================================
# 23. SAVE DROPPED FEATURES
# ============================================================

dropped_output = (
        OUTPUT_DIR
        / "MLJAR_smoke_test_dropped_features.csv"
)

pd.DataFrame({

    "Dropped_Feature":
        dropped_original_features

}).to_csv(
    dropped_output,
    index=False
)


# ============================================================
# 24. PRINT FIRST 30 SELECTED FEATURES
# ============================================================

print(
    "\nFirst 30 selected features:"
)

for number, feature in enumerate(
        selected_features[:30],
        start=1
):

    print(
        f"{number:03d}. {feature}"
    )


# ============================================================
# 25. SAVE SUMMARY
# ============================================================

summary_output = (
        OUTPUT_DIR
        / "MLJAR_smoke_test_summary.csv"
)

summary_df = pd.DataFrame([{

    "Samples_Total":
        len(X),

    "Training_Samples":
        len(X_train),

    "Test_Samples":
        len(X_test),

    "Features_Before":
        X_train.shape[1],

    "Features_Dropped":
        len(dropped_original_features),

    "Features_Selected":
        len(selected_features),

    "RF_Accuracy":
        accuracy,

    "RF_Macro_F1":
        macro_f1

}])

summary_df.to_csv(
    summary_output,
    index=False
)


# ============================================================
# 26. FINAL OUTPUT
# ============================================================

print(
    "\nSaved:"
)

print(
    selected_output
)

print(
    dropped_output
)

print(
    summary_output
)

print(
    drop_file
)

print(
    "\n" + "=" * 80
)

print(
    "MLJAR SMOKE TEST COMPLETED"
)

print(
    "=" * 80
)