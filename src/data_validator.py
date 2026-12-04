
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "raw" / "student_performance.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "outputs" / "reports" / "upload_validation_report.csv"
)

REQUIRED_COLUMNS = [
    "student_id",
    "subject",
    "attendance_pct",
    "assignment_score",
    "quiz_score",
    "midterm_score",
    "final_score"
]

NUMERIC_COLUMNS = [
    "attendance_pct",
    "assignment_score",
    "quiz_score",
    "midterm_score",
    "final_score"
]

REPORT_COLUMNS = [
    "csv_row",
    "issue_type",
    "column",
    "value",
    "details"
]


def validate_dataset(df):

    issues = []

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        for column in missing_columns:
            issues.append({
                "csv_row": None,
                "issue_type": "Missing Column",
                "column": column,
                "value": "",
                "details": "Required column is absent"
            })

        return pd.DataFrame(issues, columns=REPORT_COLUMNS)

    # Check missing and invalid text fields
    for column in ["student_id", "subject"]:

        invalid_rows = (
            df[column].isna()
            | df[column].astype("string").str.strip().eq("").fillna(False)
        )

        for idx in df.index[invalid_rows]:

            issues.append({
                "csv_row": idx + 2,
                "issue_type": "Missing Value",
                "column": column,
                "value": "",
                "details": "Student ID or subject is empty"
            })

    # Check missing numeric values and invalid ranges
    for column in NUMERIC_COLUMNS:

        missing_rows = df.index[df[column].isna()]

        for idx in missing_rows:

            issues.append({
                "csv_row": idx + 2,
                "issue_type": "Missing Value",
                "column": column,
                "value": "",
                "details": "Numeric value is missing"
            })

        numeric_values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        invalid_rows = (
            df[column].notna()
            & numeric_values.isna()
        )

        for idx in df.index[invalid_rows]:

            issues.append({
                "csv_row": idx + 2,
                "issue_type": "Invalid Numeric Value",
                "column": column,
                "value": str(df.at[idx, column]),
                "details": "Value must be numeric"
            })

        out_of_range = (
            numeric_values.notna()
            & ~numeric_values.between(0, 100)
        )

        for idx in df.index[out_of_range]:

            issues.append({
                "csv_row": idx + 2,
                "issue_type": "Out of Range",
                "column": column,
                "value": str(numeric_values.loc[idx]),
                "details": "Value must be between 0 and 100"
            })

    # Check duplicate records
    duplicate_rows = df.index[
        df.duplicated(keep=False)
    ]

    for idx in duplicate_rows:

        issues.append({
            "csv_row": idx + 2,
            "issue_type": "Duplicate Record",
            "column": "Entire Row",
            "value": "",
            "details": "Duplicate record detected"
        })

    # Check repeated student-subject combinations
    pair_duplicates = df.index[
        df.duplicated(
            subset=["student_id", "subject"],
            keep=False
        )
    ]

    for idx in pair_duplicates:

        issues.append({
            "csv_row": idx + 2,
            "issue_type": "Duplicate Subject Entry",
            "column": "student_id, subject",
            "value": "",
            "details": "Repeated student-subject combination"
        })

    return pd.DataFrame(
        issues,
        columns=REPORT_COLUMNS
    )


def main():

    print("\n========== DATASET VALIDATION ==========")

    df = pd.read_csv(INPUT_FILE)

    report = validate_dataset(df)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    report.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print(f"\nRecords checked: {len(df)}")
    print(f"Validation issues: {len(report)}")

    if report.empty:

        print("\nDataset passed all validation checks!")

    else:

        print("\nIssues detected:")

        print(
            report["issue_type"]
            .value_counts()
            .to_string()
        )

        print("\nFirst 10 issues:")

        print(
            report.head(10).to_string(index=False)
        )

    print("\nValidation report saved successfully!")

    print("\n========== COMPLETED ==========")


if __name__ == "__main__":
    main()
