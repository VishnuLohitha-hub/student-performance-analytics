
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = BASE_DIR / "data" / "raw" / "student_performance.csv"

OUTPUT_FILE = (
    BASE_DIR / "outputs" / "reports" / "data_quality_issues.csv"
)

# Required columns
REQUIRED_COLUMNS = [
    "student_id",
    "subject",
    "attendance_pct",
    "assignment_score",
    "quiz_score",
    "midterm_score",
    "final_score"
]

SCORE_COLUMNS = [
    "assignment_score",
    "quiz_score",
    "midterm_score",
    "final_score"
]

NUMERIC_COLUMNS = ["attendance_pct"] + SCORE_COLUMNS


def add_issue(issues, row_index, student_id, subject,
              issue_type, column, value, details):

    issues.append({
        "csv_row": row_index + 2,
        "student_id": student_id,
        "subject": subject,
        "issue_type": issue_type,
        "column": column,
        "value": str(value),
        "details": details
    })


def validate_dataset():

    df = pd.read_csv(INPUT_FILE)

    issues = []

    # 1. Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    print("\n========== DATA QUALITY REPORT ==========")

    # 2. Check missing values
    for column in REQUIRED_COLUMNS:

        missing_rows = df.index[df[column].isna()]

        for idx in missing_rows:

            add_issue(
                issues, idx,
                df.at[idx, "student_id"],
                df.at[idx, "subject"],
                "Missing Value",
                column,
                "",
                "Required field is empty"
            )

    # 3. Check duplicate records
    duplicate_rows = df.index[
        df.duplicated(keep=False)
    ]

    for idx in duplicate_rows:

        add_issue(
            issues, idx,
            df.at[idx, "student_id"],
            df.at[idx, "subject"],
            "Duplicate Record",
            "Entire Row",
            "",
            "Duplicate row detected"
        )

    # 4. Check duplicate student-subject combinations
    pair_duplicates = df.index[
        df.duplicated(
            subset=["student_id", "subject"],
            keep=False
        )
    ]

    for idx in pair_duplicates:

        add_issue(
            issues, idx,
            df.at[idx, "student_id"],
            df.at[idx, "subject"],
            "Duplicate Subject Entry",
            "student_id, subject",
            "",
            "Student has multiple records for the same subject"
        )

    # 5. Check numeric values and score ranges
    for column in NUMERIC_COLUMNS:

        numeric_values = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        # Detect values that cannot be converted to numbers
        invalid_numeric = (
            df[column].notna() & numeric_values.isna()
        )

        for idx in df.index[invalid_numeric]:

            add_issue(
                issues, idx,
                df.at[idx, "student_id"],
                df.at[idx, "subject"],
                "Invalid Numeric Value",
                column,
                df.at[idx, column],
                "Value must be numeric"
            )

        # Detect values outside the permitted range
        out_of_range = (
            numeric_values.notna()
            & (
                (numeric_values < 0)
                | (numeric_values > 100)
            )
        )

        for idx in df.index[out_of_range]:

            add_issue(
                issues, idx,
                df.at[idx, "student_id"],
                df.at[idx, "subject"],
                "Out of Range",
                column,
                numeric_values.loc[idx],
                "Value must be between 0 and 100"
            )

    # 6. Generate quality report
    report = pd.DataFrame(
        issues,
        columns=[
            "csv_row",
            "student_id",
            "subject",
            "issue_type",
            "column",
            "value",
            "details"
        ]
    )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    report.to_csv(OUTPUT_FILE, index=False)

    # 7. Display summary
    print(f"\nTotal records checked: {len(df)}")
    print(f"Total quality issues: {len(report)}")

    if report.empty:

        print("\nDataset validation successful!")
        print("No data quality issues detected.")

    else:

        print("\nIssues by category:")
        print(report["issue_type"].value_counts())

        print("\nDetailed issue report:")
        print(report.head(20).to_string(index=False))

    print(f"\nReport saved at: {OUTPUT_FILE}")

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    validate_dataset()
