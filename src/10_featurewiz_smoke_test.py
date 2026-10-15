from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from featurewiz import FeatureWiz


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "DGA_clean_combined_1962.csv"

OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


# ============================================================
# SAFE DIVISION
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
# FEATURE EXPANSION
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
# LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 75)
print("FEATUREWIZ SMOKE TEST")
print("=" * 75)


# ============================================================
# RECREATE A3 FEATURES
# ============================================================

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

# CO is unavailable, therefore this is Total_5Gas,
# not standard TDCG.
df["Total_5Gas"] = df[gas_columns].sum(axis=1)

safe_total = df["Total_5Gas"].replace(0, np.nan)

df["H2_share"] = df["H2_ppm"] / safe_total
df["CH4_share"] = df["CH4_ppm"] / safe_total
df["C2H6_share"] = df["C2H6_ppm"] / safe_total
df["C2H4_share"] = df["C2H4_ppm"] / safe_total
df["C2H2_share"] = df["C2H2_ppm"] / safe_total

share_columns = [
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]

df[share_columns] = (
    df[share_columns]
    .replace([np.inf, -np.inf], np.nan)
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

    # Existing DGA ratios
    "Ratio_CH4_H2",
    "Ratio_C2H2_C2H4",
    "Ratio_C2H4_C2H6",

    # Physical features
    "Total_5Gas",
    "H2_share",
    "CH4_share",
    "C2H6_share",
    "C2H4_share",
    "C2H2_share"
]


# ============================================================
# CREATE A4 FEATURES
# ============================================================

X = expand_features(
    df,
    base_features
)

# ============================================================
# TARGET
# ============================================================

label_encoder = LabelEncoder()

# IMPORTANT:
# FeatureWiz requires y to have a pandas index.
# Therefore keep the encoded target as a pandas Series.
y = pd.Series(
    label_encoder.fit_transform(df["Fault_Class"]),
    index=df.index,
    name="Fault_Class"
)


# ============================================================
# BASIC CHECKS
# ============================================================

print("Samples:", X.shape[0])
print("A4 features before FeatureWiz:", X.shape[1])
print("Classes:", list(label_encoder.classes_))

print(
    "Missing values in X:",
    X.isnull().sum().sum()
)

print(
    "Infinite values in X:",
    np.isinf(X.to_numpy(dtype=float)).sum()
)

print(
    "Target type:",
    type(y).__name__
)


# ============================================================
# ONE STRATIFIED TRAIN/TEST SPLIT
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Test samples    :", len(X_test))

print(
    "y_train type   :",
    type(y_train).__name__
)


# ============================================================
# FEATUREWIZ
# ============================================================

print("\nRunning FeatureWiz on TRAINING DATA ONLY...")
print("This may take some time.\n")

wiz = FeatureWiz(
    feature_engg="",
    transform_target=False,
    verbose=0
)

# FeatureWiz is fitted ONLY on training data.
X_train_selected, y_train_selected = wiz.fit_transform(
    X_train,
    y_train
)

# Apply the already-fitted selector to unseen test data.
X_test_selected = wiz.transform(
    X_test
)


# ============================================================
# RESULTS
# ============================================================

selected_features = list(wiz.features)

print("\n" + "=" * 75)
print("FEATUREWIZ RESULT")
print("=" * 75)

print(
    "Features before selection:",
    X_train.shape[1]
)

print(
    "Features after selection :",
    len(selected_features)
)

print(
    "Training transformed shape:",
    X_train_selected.shape
)

print(
    "Test transformed shape    :",
    X_test_selected.shape
)

print("\nSelected features:")

for i, feature in enumerate(
        selected_features,
        start=1
):
    print(
        f"{i:03d}. {feature}"
    )


# ============================================================
# SAVE SELECTED FEATURES
# ============================================================

output_file = (
        OUTPUT_DIR
        / "FeatureWiz_smoke_test_selected_features.csv"
)

pd.DataFrame({
    "Selected_Feature": selected_features
}).to_csv(
    output_file,
    index=False
)

print("\nSaved:")
print(output_file)

print("\n" + "=" * 75)
print("FEATUREWIZ SMOKE TEST COMPLETED")
print("=" * 75)