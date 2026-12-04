
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = BASE_DIR / "data" / "raw" / "student_performance.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

SCORE_COLUMNS = [
    "assignment_score",
    "quiz_score",
    "midterm_score",
    "final_score"
]


def load_dataset():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    return pd.read_csv(INPUT_FILE)


def calculate_student_summary(df):

    # Calculate average assessment score for each subject record
    df["assessment_average"] = df[SCORE_COLUMNS].mean(axis=1)

    # Aggregate performance for each student
    student_summary = (
        df.groupby("student_id", as_index=False)
        .agg(
            attendance_average=("attendance_pct", "mean"),
            assignment_average=("assignment_score", "mean"),
            quiz_average=("quiz_score", "mean"),
            midterm_average=("midterm_score", "mean"),
            final_average=("final_score", "mean"),
            overall_average=("assessment_average", "mean"),
            subjects_count=("subject", "nunique")
        )
    )

    # Rank students by overall average
    student_summary["rank"] = (
        student_summary["overall_average"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    return student_summary.sort_values(
        by=["rank", "student_id"]
    )


def calculate_subject_summary(df):

    # Calculate average assessment score for each record
    df["assessment_average"] = df[SCORE_COLUMNS].mean(axis=1)

    # Aggregate results subject-wise
    subject_summary = (
        df.groupby("subject", as_index=False)
        .agg(
            student_count=("student_id", "nunique"),
            attendance_average=("attendance_pct", "mean"),
            assignment_average=("assignment_score", "mean"),
            quiz_average=("quiz_score", "mean"),
            midterm_average=("midterm_score", "mean"),
            final_average=("final_score", "mean"),
            overall_average=("assessment_average", "mean"),
            score_std=("assessment_average", "std"),
            minimum_score=("assessment_average", "min"),
            maximum_score=("assessment_average", "max")
        )
    )

    return subject_summary.sort_values(
        by="overall_average",
        ascending=False
    )


def perform_analysis():

    df = load_dataset()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    student_summary = calculate_student_summary(df)

    subject_summary = calculate_subject_summary(df)

    # Export reports
    student_summary.to_csv(
        OUTPUT_DIR / "student_summary.csv",
        index=False
    )

    subject_summary.to_csv(
        OUTPUT_DIR / "subject_summary.csv",
        index=False
    )

    print("\n========== STATISTICAL ANALYSIS ==========")

    print(f"\nTotal students: {df['student_id'].nunique()}")
    print(f"Total subjects: {df['subject'].nunique()}")

    print("\nTOP 10 STUDENTS:")

    print(
        student_summary[
            ["rank", "student_id", "overall_average"]
        ].head(10).to_string(index=False)
    )

    print("\nSUBJECT-WISE PERFORMANCE:")

    print(
        subject_summary[
            ["subject", "overall_average", "score_std"]
        ].round(2).to_string(index=False)
    )

    print("\nReports generated successfully!")

    print("1. student_summary.csv")
    print("2. subject_summary.csv")

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    perform_analysis()
