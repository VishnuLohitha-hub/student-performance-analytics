
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from src.data_validator import validate_dataset

# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "raw" / "student_performance.csv"

SCORE_COLUMNS = [
    "assignment_score",
    "quiz_score",
    "midterm_score",
    "final_score"
]

NUMERIC_COLUMNS = ["attendance_pct"] + SCORE_COLUMNS

REQUIRED_COLUMNS = [
    "student_id",
    "subject",
    "attendance_pct",
    *SCORE_COLUMNS
]

st.set_page_config(
    page_title="Student Performance Analytics",
    page_icon="📊",
    layout="wide"
)

sns.set_theme(style="whitegrid")


# ==========================================
# DATA LOADING
# ==========================================

@st.cache_data
def load_sample_data():

    return pd.read_csv(DATA_FILE)


def prepare_dataset(df):

    df = df.copy()

    # Convert validated numerical columns
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column])

    # Calculate average assessment score
    df["assessment_average"] = df[
        SCORE_COLUMNS
    ].mean(axis=1)

    return df


# ==========================================
# DASHBOARD HEADER
# ==========================================

st.title("📊 Student Performance Analytics")

st.markdown(
    """
    An interactive academic analytics platform
    built using Python, Pandas, Matplotlib,
    Seaborn and Streamlit.
    """
)

st.divider()


# ==========================================
# DATASET SOURCE SELECTION
# ==========================================

st.sidebar.title("Dataset Configuration")

dataset_source = st.sidebar.radio(
    "Choose Dataset",
    ["Sample Dataset", "Upload Your CSV"]
)

df = None

if dataset_source == "Sample Dataset":

    try:
        df = load_sample_data()

        st.sidebar.success("Sample dataset loaded.")

    except (FileNotFoundError, pd.errors.EmptyDataError):
        st.error("Sample dataset could not be loaded.")
        st.stop()

else:

    uploaded_file = st.sidebar.file_uploader(
        "Upload student CSV",
        type=["csv"]
    )

    if uploaded_file is None:

        st.info("Upload a CSV file to begin analysis.")
        st.stop()

    try:

        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.error("The uploaded dataset is empty.")
            st.stop()

    except (pd.errors.ParserError, UnicodeDecodeError, ValueError):
        st.error("Unable to read the uploaded CSV.")
        st.stop()

    st.sidebar.success("CSV uploaded successfully!")


# ==========================================
# DATA VALIDATION
# ==========================================

st.subheader("Dataset Validation")

validation_report = validate_dataset(df)

if not validation_report.empty:

    st.error(
        f"Dataset contains {len(validation_report)} "
        "data quality issues."
    )

    st.dataframe(
        validation_report,
        use_container_width=True
    )

    report_csv = validation_report.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Validation Report",
        data=report_csv,
        file_name="validation_report.csv",
        mime="text/csv"
    )

    st.warning(
        "Please correct the reported issues and upload "
        "the dataset again. Analysis has been stopped."
    )

    st.stop()


st.success(
    f"Validation successful! {len(df)} records passed."
)


# ==========================================
# DATA PREPARATION
# ==========================================

df = prepare_dataset(df)

st.divider()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("Analysis Filters")

subjects = sorted(df["subject"].unique())

selected_subjects = st.sidebar.multiselect(
    "Select Subjects",
    options=subjects,
    default=subjects
)

if not selected_subjects:

    st.warning("Select at least one subject.")
    st.stop()


filtered_df = df[
    df["subject"].isin(selected_subjects)
].copy()


# ==========================================
# STUDENT SUMMARY
# ==========================================

student_summary = (
    filtered_df.groupby("student_id", as_index=False)
    .agg(
        overall_average=("assessment_average", "mean"),
        attendance_average=("attendance_pct", "mean"),
        subjects_count=("subject", "nunique")
    )
)

student_summary["performance_category"] = pd.cut(
    student_summary["overall_average"],
    bins=[-float("inf"), 50, 70, 85, float("inf")],
    labels=[
        "At Risk",
        "Needs Improvement",
        "Good",
        "Excellent"
    ],
    right=False
)


# ==========================================
# PERFORMANCE FILTER
# ==========================================

categories = [
    "Excellent",
    "Good",
    "Needs Improvement",
    "At Risk"
]

selected_categories = st.sidebar.multiselect(
    "Performance Category",
    options=categories,
    default=categories
)

student_summary = student_summary[
    student_summary["performance_category"].isin(
        selected_categories
    )
]

if student_summary.empty:

    st.warning("No students match these filters.")
    st.stop()


selected_ids = set(student_summary["student_id"])

analysis_df = filtered_df[
    filtered_df["student_id"].isin(selected_ids)
].copy()


# ==========================================
# KPI METRICS
# ==========================================

st.subheader("Academic Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Students",
    student_summary["student_id"].nunique()
)

col2.metric(
    "Average Score",
    f"{student_summary['overall_average'].mean():.2f}"
)

col3.metric(
    "Average Attendance",
    f"{student_summary['attendance_average'].mean():.2f}%"
)

col4.metric(
    "Subjects Selected",
    analysis_df["subject"].nunique()
)

st.divider()


# ==========================================
# SUBJECT COMPARISON
# ==========================================

st.subheader("Subject-wise Performance")

subject_summary = (
    analysis_df.groupby("subject")["assessment_average"]
    .mean()
    .sort_values(ascending=False)
)

fig1, ax1 = plt.subplots(figsize=(10, 5))

sns.barplot(
    x=subject_summary.index,
    y=subject_summary.values,
    ax=ax1
)

ax1.set_title("Average Score by Subject")
ax1.set_xlabel("Subject")
ax1.set_ylabel("Average Score")

ax1.tick_params(
    axis="x",
    rotation=25
)

fig1.tight_layout()

st.pyplot(fig1)
plt.close(fig1)


# ==========================================
# SCORE DISTRIBUTION
# ==========================================

st.subheader("Assessment Score Distribution")

melted = analysis_df.melt(
    id_vars=["student_id", "subject"],
    value_vars=SCORE_COLUMNS,
    var_name="Assessment",
    value_name="Score"
)

fig2, ax2 = plt.subplots(figsize=(10, 5))

sns.boxplot(
    data=melted,
    x="Assessment",
    y="Score",
    ax=ax2
)

ax2.set_title("Distribution of Assessment Scores")

fig2.tight_layout()

st.pyplot(fig2)
plt.close(fig2)


# ==========================================
# ATTENDANCE ANALYSIS
# ==========================================

st.subheader("Attendance vs Academic Performance")

fig3, ax3 = plt.subplots(figsize=(9, 5))

sns.regplot(
    data=student_summary,
    x="attendance_average",
    y="overall_average",
    ax=ax3,
    scatter_kws={"alpha": 0.6}
)

ax3.set_xlabel("Average Attendance (%)")
ax3.set_ylabel("Average Academic Score")

fig3.tight_layout()

st.pyplot(fig3)
plt.close(fig3)


# ==========================================
# CORRELATION HEATMAP
# ==========================================

st.subheader("Academic Correlation Heatmap")

correlation_data = analysis_df[
    NUMERIC_COLUMNS
]

correlation_matrix = correlation_data.corr()

fig4, ax4 = plt.subplots(figsize=(9, 6))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    ax=ax4
)

fig4.tight_layout()

st.pyplot(fig4)
plt.close(fig4)


# ==========================================
# TOP STUDENTS
# ==========================================

st.subheader("Top Performing Students")

top_students = student_summary.sort_values(
    "overall_average",
    ascending=False
).head(10)

st.dataframe(
    top_students.round(2),
    use_container_width=True
)


# ==========================================
# DOWNLOAD REPORT
# ==========================================

st.subheader("Download Analytical Report")

report_csv = student_summary.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Student Report",
    data=report_csv,
    file_name="student_performance_report.csv",
    mime="text/csv"
)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Student Performance Analytics | "
    "Python | Pandas | NumPy | Matplotlib | "
    "Seaborn | Streamlit"
)
