from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"

FEATUREWIZ_FILE = (
        OUTPUT_DIR
        / "A5_FeatureWiz_features_by_fold.csv"
)

MLJAR_FILE = (
        OUTPUT_DIR
        / "A5_MLJAR_features_by_fold.csv"
)

PAIRWISE_FILE = (
        OUTPUT_DIR
        / "Feature_Selection_Pairwise_Jaccard.csv"
)

SUMMARY_FILE = (
        OUTPUT_DIR
        / "Feature_Selection_Stability_Summary.csv"
)

FREQUENCY_FILE = (
        OUTPUT_DIR
        / "Feature_Selection_Frequency_Comparison.csv"
)

CROSS_METHOD_FILE = (
        OUTPUT_DIR
        / "FeatureWiz_MLJAR_SameFold_Jaccard.csv"
)


# ============================================================
# LOAD AND VALIDATE
# ============================================================

print("=" * 80)
print("DGA FYP - FEATURE SELECTION STABILITY")
print("=" * 80)


for path in [
    FEATUREWIZ_FILE,
    MLJAR_FILE
]:

    if not path.exists():

        raise FileNotFoundError(
            f"Missing file:\n{path}"
        )


featurewiz_df = pd.read_csv(
    FEATUREWIZ_FILE
)

mljar_df = pd.read_csv(
    MLJAR_FILE
)


for name, dataframe in [
    ("FeatureWiz", featurewiz_df),
    ("MLJAR", mljar_df)
]:

    required = {
        "Fold",
        "Feature"
    }

    if not required.issubset(
            dataframe.columns
    ):

        raise ValueError(
            f"{name} file must contain "
            "'Fold' and 'Feature' columns."
        )


# ============================================================
# REMOVE DUPLICATES WITHIN FOLD
# ============================================================

featurewiz_df = (
    featurewiz_df[
        [
            "Fold",
            "Feature"
        ]
    ]
    .drop_duplicates()
    .copy()
)


mljar_df = (
    mljar_df[
        [
            "Fold",
            "Feature"
        ]
    ]
    .drop_duplicates()
    .copy()
)


# ============================================================
# CREATE SETS BY FOLD
# ============================================================

def create_fold_sets(
        dataframe
):

    result = {}

    for fold in sorted(
            dataframe[
                "Fold"
            ].unique()
    ):

        features = set(

            dataframe.loc[
                dataframe[
                    "Fold"
                ]
                == fold,
                "Feature"
            ]
            .astype(str)
            .tolist()
        )

        result[
            int(fold)
        ] = features

    return result


featurewiz_sets = create_fold_sets(
    featurewiz_df
)

mljar_sets = create_fold_sets(
    mljar_df
)


expected_folds = set(
    range(
        1,
        11
    )
)


if set(
        featurewiz_sets.keys()
) != expected_folds:

    raise ValueError(
        "FeatureWiz does not contain "
        "exactly folds 1-10."
    )


if set(
        mljar_sets.keys()
) != expected_folds:

    raise ValueError(
        "MLJAR does not contain "
        "exactly folds 1-10."
    )


# ============================================================
# JACCARD
# ============================================================

def jaccard(
        set_a,
        set_b
):

    union = (
            set_a
            | set_b
    )

    if len(
            union
    ) == 0:

        return 1.0

    intersection = (
            set_a
            & set_b
    )

    return (
            len(
                intersection
            )
            / len(
        union
    )
    )


# ============================================================
# WITHIN-METHOD PAIRWISE JACCARD
# ============================================================

pairwise_rows = []


for method_name, fold_sets in [

    (
            "FeatureWiz",
            featurewiz_sets
    ),

    (
            "MLJAR",
            mljar_sets
    )
]:

    for (
            fold_a,
            fold_b
    ) in combinations(
        sorted(
            fold_sets.keys()
        ),
        2
    ):

        features_a = (
            fold_sets[
                fold_a
            ]
        )

        features_b = (
            fold_sets[
                fold_b
            ]
        )

        intersection = (
                features_a
                & features_b
        )

        union = (
                features_a
                | features_b
        )


        pairwise_rows.append({

            "Method":
                method_name,

            "Fold_A":
                fold_a,

            "Fold_B":
                fold_b,

            "Features_A":
                len(
                    features_a
                ),

            "Features_B":
                len(
                    features_b
                ),

            "Intersection":
                len(
                    intersection
                ),

            "Union":
                len(
                    union
                ),

            "Jaccard":
                jaccard(
                    features_a,
                    features_b
                )
        })


pairwise_df = pd.DataFrame(
    pairwise_rows
)


# ============================================================
# STABILITY SUMMARY
# ============================================================

summary_rows = []


for method_name, fold_sets in [

    (
            "FeatureWiz",
            featurewiz_sets
    ),

    (
            "MLJAR",
            mljar_sets
    )
]:

    subset_sizes = np.array(
        [
            len(
                fold_sets[
                    fold
                ]
            )

            for fold in sorted(
            fold_sets
        )
        ],
        dtype=float
    )


    method_jaccard = (

        pairwise_df.loc[
            pairwise_df[
                "Method"
            ]
            == method_name,
            "Jaccard"
        ]
        .to_numpy(
            dtype=float
        )
    )


    all_sets = list(
        fold_sets.values()
    )


    intersection_all = set.intersection(
        *all_sets
    )


    union_all = set.union(
        *all_sets
    )


    # Count feature selection frequency
    all_features = sorted(
        union_all
    )


    frequencies = {

        feature:
            sum(
                feature
                in fold_sets[
                    fold
                ]

                for fold in fold_sets
            )

        for feature in all_features
    }


    selected_all_10 = sum(

        count == 10

        for count in frequencies.values()
    )


    selected_at_least_8 = sum(

        count >= 8

        for count in frequencies.values()
    )


    summary_rows.append({

        "Method":
            method_name,

        "Mean_Selected_Features":
            subset_sizes.mean(),

        "SD_Selected_Features":
            subset_sizes.std(
                ddof=1
            ),

        "Min_Selected_Features":
            subset_sizes.min(),

        "Max_Selected_Features":
            subset_sizes.max(),

        "Mean_Jaccard":
            method_jaccard.mean(),

        "SD_Jaccard":
            method_jaccard.std(
                ddof=1
            ),

        "Median_Jaccard":
            np.median(
                method_jaccard
            ),

        "Min_Jaccard":
            method_jaccard.min(),

        "Max_Jaccard":
            method_jaccard.max(),

        "Features_Selected_All_10_Folds":
            selected_all_10,

        "Features_Selected_At_Least_8_Folds":
            selected_at_least_8,

        "Intersection_All_10_Folds":
            len(
                intersection_all
            ),

        "Union_Across_10_Folds":
            len(
                union_all
            )
    })


summary_df = pd.DataFrame(
    summary_rows
)


# ============================================================
# FEATURE FREQUENCY TABLE
# ============================================================

all_features = sorted(

    set(
        featurewiz_df[
            "Feature"
        ]
    )

    | set(
        mljar_df[
            "Feature"
        ]
    )
)


frequency_rows = []


for feature in all_features:

    fw_count = sum(

        feature
        in featurewiz_sets[
            fold
        ]

        for fold in featurewiz_sets
    )


    mljar_count = sum(

        feature
        in mljar_sets[
            fold
        ]

        for fold in mljar_sets
    )


    frequency_rows.append({

        "Feature":
            feature,

        "FeatureWiz_Selected_Folds":
            fw_count,

        "FeatureWiz_Frequency":
            fw_count / 10,

        "MLJAR_Selected_Folds":
            mljar_count,

        "MLJAR_Frequency":
            mljar_count / 10
    })


frequency_df = pd.DataFrame(
    frequency_rows
)


frequency_df[
    "Mean_Selector_Frequency"
] = (

            frequency_df[
                "FeatureWiz_Frequency"
            ]

            + frequency_df[
                "MLJAR_Frequency"
            ]

    ) / 2


frequency_df = (
    frequency_df
    .sort_values(
        [
            "Mean_Selector_Frequency",
            "FeatureWiz_Frequency",
            "MLJAR_Frequency"
        ],
        ascending=False
    )
    .reset_index(
        drop=True
    )
)


# ============================================================
# SAME-FOLD FEATUREWIZ VS MLJAR AGREEMENT
# ============================================================

cross_rows = []


for fold in range(
        1,
        11
):

    fw_features = (
        featurewiz_sets[
            fold
        ]
    )

    mljar_features = (
        mljar_sets[
            fold
        ]
    )


    intersection = (
            fw_features
            & mljar_features
    )

    union = (
            fw_features
            | mljar_features
    )


    cross_rows.append({

        "Fold":
            fold,

        "FeatureWiz_Count":
            len(
                fw_features
            ),

        "MLJAR_Count":
            len(
                mljar_features
            ),

        "Intersection":
            len(
                intersection
            ),

        "Union":
            len(
                union
            ),

        "Jaccard":
            jaccard(
                fw_features,
                mljar_features
            )
    })


cross_df = pd.DataFrame(
    cross_rows
)


# ============================================================
# PRINT RESULTS
# ============================================================

print(
    "\n" + "=" * 80
)

print(
    "FEATURE SELECTION STABILITY SUMMARY"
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


print(
    "\n" + "=" * 80
)

print(
    "FEATUREWIZ VS MLJAR SAME-FOLD AGREEMENT"
)

print(
    "=" * 80
)


print(
    cross_df
    .round(4)
    .to_string(
        index=False
    )
)


print(
    "\nMean same-fold Jaccard:"
)

print(
    round(
        cross_df[
            "Jaccard"
        ].mean(),
        4
    )
)


print(
    "\n" + "=" * 80
)

print(
    "TOP 30 MOST CONSISTENT FEATURES ACROSS BOTH SELECTORS"
)

print(
    "=" * 80
)


print(
    frequency_df
    .head(30)
    .round(4)
    .to_string(
        index=False
    )
)


# ============================================================
# SAVE
# ============================================================

pairwise_df.to_csv(
    PAIRWISE_FILE,
    index=False
)

summary_df.to_csv(
    SUMMARY_FILE,
    index=False
)

frequency_df.to_csv(
    FREQUENCY_FILE,
    index=False
)

cross_df.to_csv(
    CROSS_METHOD_FILE,
    index=False
)


print(
    "\nSaved:"
)

print(
    PAIRWISE_FILE
)

print(
    SUMMARY_FILE
)

print(
    FREQUENCY_FILE
)

print(
    CROSS_METHOD_FILE
)


print(
    "\n" + "=" * 80
)

print(
    "FEATURE SELECTION STABILITY COMPLETED"
)

print(
    "=" * 80
)