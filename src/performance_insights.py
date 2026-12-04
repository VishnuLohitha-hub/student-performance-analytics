
import pandas as pd
import numpy as np
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

STUDENT_FILE = (
    BASE_DIR / "data" / "processed" / "student_summary.csv"
)

RAW_FILE = (
    BASE_DIR / "data" / "raw" / "student_performance.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs" / "reports"


def categorize_performance(score):

    if score >= 85:
        return "Excellent"

    elif score >= 70:
        return "Good"

    elif score >= 50:
        return "Needs Improvement"

    return "At Risk"


def generate_student_insights():

    students = pd.read_csv(STUDENT_FILE)

    # Categorize students
    students["performance_category"] = (
        students["overall_average"]
        .apply(categorize_performance)
    )

    # Identify students requiring additional review
    students["support_flag"] = np.where(
        students["overall_average"] < 50,
        "Review Required",
        "No Flag"
    )

    # Sort students by performance
    students = students.sort_values(
        "overall_average",
        ascending=False
    )

    return students


def generate_subject_insights():

    df = pd.read_csv(RAW_FILE)

    score_columns = [
        "assignment_score",
        "quiz_score",
        "midterm_score",
        "final_score"
    ]

    df["assessment_average"] = (
        df[score_columns].mean(axis=1)
    )

    subject_report = (
        df.groupby("subject", as_index=False)
        .agg(
            average_score=("assessment_average", "mean"),
            average_attendance=("attendance_pct", "mean"),
            score_std=("assessment_average", "std"),
            highest_score=("assessment_average", "max"),
            lowest_score=("assessment_average", "min")
        )
    )

    subject_report["performance_level"] = (
        subject_report["average_score"]
        .apply(categorize_performance)
    )

    subject_report = subject_report.sort_values(
        "average_score",
        ascending=False
    )

    return subject_report


def generate_correlation_report():

    students = pd.read_csv(STUDENT_FILE)

    # Overall student-level correlation
    overall_corr = students[
        ["attendance_average", "overall_average"]
    ].corr().iloc[0, 1]

    # Subject-level correlation
    df = pd.read_csv(RAW_FILE)

    score_columns = [
        "assignment_score",
        "quiz_score",
        "midterm_score",
        "final_score"
    ]

    df["assessment_average"] = (
        df[score_columns].mean(axis=1)
    )

    results = [{
        "subject": "Overall",
        "correlation": overall_corr
    }]

    for subject, group in df.groupby("subject"):

        correlation = group[
            ["attendance_pct", "assessment_average"]
        ].corr().iloc[0, 1]

        results.append({
            "subject": subject,
            "correlation": correlation
        })

    return pd.DataFrame(results)


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n========== PERFORMANCE INSIGHTS ==========")

    # Student analysis
    students = generate_student_insights()

    students.to_csv(
        OUTPUT_DIR / "student_performance_categories.csv",
        index=False
    )

    print("\nPERFORMANCE CATEGORY DISTRIBUTION:")

    print(
        students["performance_category"]
        .value_counts()
        .to_string()
    )

    print("\nTOP 5 STUDENTS:")

    print(
        students[
            ["student_id", "overall_average",
             "performance_category"]
        ].head(5).to_string(index=False)
    )

    print("\nSTUDENTS FLAGGED FOR REVIEW:")

    flagged = students[
        students["support_flag"] == "Review Required"
    ]

    if flagged.empty:
        print("No students flagged under the project threshold.")

    else:
        print(
            flagged[
                ["student_id", "overall_average"]
            ].to_string(index=False)
        )

    # Subject analysis
    subjects = generate_subject_insights()

    subjects.to_csv(
        OUTPUT_DIR / "subject_performance_insights.csv",
        index=False
    )

    print("\nSUBJECT COMPARISON:")

    print(
        subjects[
            ["subject", "average_score",
             "performance_level"]
        ].round(2).to_string(index=False)
    )

    print("\nHighest performing subject:")
    print(subjects.iloc[0]["subject"])

    print("\nLowest performing subject:")
    print(subjects.iloc[-1]["subject"])

    # Correlation analysis
    correlation = generate_correlation_report()

    correlation.to_csv(
        OUTPUT_DIR / "attendance_correlation.csv",
        index=False
    )

    print("\nATTENDANCE AND SCORE CORRELATION:")

    print(correlation.round(3).to_string(index=False))

    print("\nAll insight reports generated successfully!")

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    main()
