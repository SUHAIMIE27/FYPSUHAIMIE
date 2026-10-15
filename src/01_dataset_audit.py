from pathlib import Path
import pandas as pd
import numpy as np

# =========================
# 1. LOAD DATASET
# =========================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
file_path = PROJECT_ROOT / "data" / "DGA_clean_combined_1962.csv"

print("Dataset path:", file_path)

df = pd.read_csv(file_path)

print("=" * 60)
print("DGA DATASET AUDIT")
print("=" * 60)

# =========================
# 2. BASIC INFORMATION
# =========================
print("\n1. DATASET SHAPE")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n2. COLUMN NAMES")
for col in df.columns:
    print("-", col)

print("\n3. DATA TYPES")
print(df.dtypes)

# =========================
# 3. MISSING VALUES
# =========================
print("\n4. MISSING VALUES")
print(df.isnull().sum())

# =========================
# 4. DUPLICATES
# =========================
print("\n5. DUPLICATE ROWS")
print("Exact duplicate rows:", df.duplicated().sum())

if "Sample_ID" in df.columns:
    print(
        "Duplicate Sample_ID:",
        df["Sample_ID"].duplicated().sum()
    )

# =========================
# 5. TARGET DISTRIBUTION
# =========================
print("\n6. FAULT CLASS DISTRIBUTION")

class_counts = df["Fault_Class"].value_counts()

class_percentages = (
    df["Fault_Class"]
    .value_counts(normalize=True)
    .mul(100)
)

class_table = pd.DataFrame({
    "Count": class_counts,
    "Percentage": class_percentages
})

print(class_table.round(2))

# =========================
# 6. NUMERIC SUMMARY
# =========================
print("\n7. NUMERICAL SUMMARY")

numeric_df = df.select_dtypes(include=np.number)

print(numeric_df.describe().T)

# =========================
# 7. ZERO VALUES
# =========================
print("\n8. ZERO VALUES")

gas_columns = [
    "H2_ppm",
    "CH4_ppm",
    "C2H6_ppm",
    "C2H4_ppm",
    "C2H2_ppm"
]

for col in gas_columns:
    if col in df.columns:
        print(
            f"{col}: {(df[col] == 0).sum()} zero values"
        )

# =========================
# 8. CHECK INFINITE VALUES
# =========================
print("\n9. INFINITE VALUES")

numeric_only = df.select_dtypes(include=np.number)

infinite_found = False

for col in numeric_only.columns:
    inf_count = np.isinf(numeric_only[col]).sum()

    if inf_count > 0:
        infinite_found = True
        print(f"{col}: {inf_count}")

if not infinite_found:
    print("No infinite values detected.")

print("\nAudit complete.")