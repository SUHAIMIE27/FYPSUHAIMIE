from pathlib import Path
import pandas as pd

# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "DGA_clean_combined_1962.csv"
OUTPUT_PATH = PROJECT_ROOT / "outputs"

OUTPUT_PATH.mkdir(exist_ok=True)

# ============================================================
# LOAD DATASET
# ============================================================

df = pd.read_csv(DATA_PATH)

print("=" * 70)
print("DGA FYP - FAULT ONTOLOGY CHECK")
print("=" * 70)

# ============================================================
# TARGET CHECK
# ============================================================

target = "Fault_Class"

if target not in df.columns:
    raise ValueError("Fault_Class column not found.")

classes = sorted(df[target].unique())

print("\n1. DETECTED FAULT CLASSES")

for fault_class in classes:
    print("-", fault_class)

print("\nNumber of classes:", len(classes))

# ============================================================
# CLASS DISTRIBUTION
# ============================================================

counts = df[target].value_counts()

percentages = (
    df[target]
    .value_counts(normalize=True)
    .mul(100)
)

class_summary = pd.DataFrame({
    "Count": counts,
    "Percentage": percentages
})

print("\n2. CLASS DISTRIBUTION")
print(class_summary.round(2))

# ============================================================
# IMBALANCE
# ============================================================

largest_class = counts.max()
smallest_class = counts.min()
imbalance_ratio = largest_class / smallest_class

print("\n3. CLASS IMBALANCE")

print("Largest class :", counts.idxmax(), largest_class)
print("Smallest class:", counts.idxmin(), smallest_class)
print(
    "Largest / smallest ratio:",
    round(imbalance_ratio, 2)
)

# ============================================================
# PROPOSED CLASSIFICATION STRUCTURE
# ============================================================

print("\n4. INITIAL CLASSIFICATION STRUCTURE")

expected_classes = [
    "Normal",
    "PD",
    "D1",
    "D2",
    "T1",
    "T2",
    "T3"
]

print("Initial modelling strategy:")
print("7-class multiclass classification")

for label in expected_classes:
    print("-", label)

missing_classes = set(expected_classes) - set(classes)
unexpected_classes = set(classes) - set(expected_classes)

if missing_classes:
    print("\nWARNING - expected classes missing:")
    print(missing_classes)

if unexpected_classes:
    print("\nWARNING - unexpected classes detected:")
    print(unexpected_classes)

# ============================================================
# SAVE CLASS SUMMARY
# ============================================================

output_file = OUTPUT_PATH / "fault_class_distribution.csv"

class_summary.to_csv(output_file)

print("\nSaved:")
print(output_file)

print("\n" + "=" * 70)
print("FAULT ONTOLOGY CHECK COMPLETED")
print("=" * 70)