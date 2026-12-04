
import pandas as pd
import pytest

from src.data_validator import validate_dataset
from src.performance_insights import categorize_performance


# -----------------------------------------
# TEST DATA
# -----------------------------------------

def create_valid_dataset():

    return pd.DataFrame({
        "student_id": ["STU001", "STU002"],
        "subject": ["Python", "Mathematics"],
        "attendance_pct": [85.0, 90.0],
        "assignment_score": [80, 75],
        "quiz_score": [85, 80],
        "midterm_score": [78, 82],
        "final_score": [88, 90]
    })


# -----------------------------------------
# DATA VALIDATION TESTS
# -----------------------------------------

def test_valid_dataset_passes():

    df = create_valid_dataset()

    report = validate_dataset(df)

    assert report.empty


def test_missing_column_is_detected():

    df = create_valid_dataset()

    df = df.drop(columns=["quiz_score"])

    report = validate_dataset(df)

    assert "Missing Column" in report["issue_type"].values


def test_missing_values_are_detected():

    df = create_valid_dataset()

    df.loc[0, "attendance_pct"] = None

    report = validate_dataset(df)

    assert "Missing Value" in report["issue_type"].values


def test_invalid_numeric_value_is_detected():

    df = create_valid_dataset()

    df["quiz_score"] = df["quiz_score"].astype(object)

    df.loc[0, "quiz_score"] = "invalid"

    report = validate_dataset(df)

    assert "Invalid Numeric Value" in report["issue_type"].values


def test_out_of_range_score_is_detected():

    df = create_valid_dataset()

    df.loc[0, "final_score"] = 105

    report = validate_dataset(df)

    assert "Out of Range" in report["issue_type"].values


def test_duplicate_records_are_detected():

    df = create_valid_dataset()

    df = pd.concat(
        [df, df.iloc[[0]]],
        ignore_index=True
    )

    report = validate_dataset(df)

    assert "Duplicate Record" in report["issue_type"].values


def test_duplicate_student_subject_is_detected():

    df = create_valid_dataset()

    duplicate = df.iloc[[0]].copy()

    duplicate["assignment_score"] = 95

    df = pd.concat(
        [df, duplicate],
        ignore_index=True
    )

    report = validate_dataset(df)

    assert (
        "Duplicate Subject Entry"
        in report["issue_type"].values
    )


# -----------------------------------------
# PERFORMANCE CLASSIFICATION TESTS
# -----------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (40, "At Risk"),
        (49.99, "At Risk"),
        (50, "Needs Improvement"),
        (69.99, "Needs Improvement"),
        (70, "Good"),
        (84.99, "Good"),
        (85, "Excellent"),
        (100, "Excellent")
    ]
)
def test_performance_classification(score, expected):

    result = categorize_performance(score)

    assert result == expected
