
import pandas as pd
from pathlib import Path

# Locate the dataset
DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "student_performance.csv"
)


def inspect_dataset():

    # Load CSV into a DataFrame
    df = pd.read_csv(DATA_FILE)

    print("\n========== DATASET OVERVIEW ==========")

    # Display first records
    print("\nFirst 5 Records:")
    print(df.head())

    # Display last records
    print("\nLast 5 Records:")
    print(df.tail())

    # Dataset dimensions
    print("\nDataset Shape:")
    print(df.shape)

    # Column information
    print("\nColumn Information:")
    df.info()

    # Missing value analysis
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Duplicate record analysis
    print("\nDuplicate Records:")
    print(df.duplicated().sum())

    # Statistical summary
    print("\nNumerical Statistical Summary:")
    print(df.describe())

    # Subject distribution
    print("\nRecords Per Subject:")
    print(df["subject"].value_counts())

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    inspect_dataset()
