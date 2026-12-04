
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from src.data_validator import validate_dataset
from src.performance_insights import categorize_performance

# ==========================================
# CONFIGURATION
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

st.set_page_config(
    page_title="Student Analytics Pro",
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

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column])

    df["assessment_average"] = (
        df[SCORE_COLUMNS].mean(axis=1)
    )

    return df


# ==========================================
# HEADER
# ==========================================

st.title("📊 Student Performance Analytics Pro")

st.markdown(
    """
    **Academic Intelligence Dashboard**

    Explore student performance, compare subjects,
    investigate academic patterns and generate reports.
    """
)

st.divider()


# ==========================================
# DATASET SOURCE
# ==========================================

st.sidebar.header("Dataset Settings")

source = st.sidebar.radio(
    "Dataset Source",
    ["Sample Dataset", "Upload CSV"]
)

if source == "Sample Dataset":

    try:
        df = load_sample_data()

    except (FileNotFoundError, pd.errors.EmptyDataError):
        st.error("Sample dataset is unavailable.")
        st.stop()

else:

    uploaded_file = st.sidebar.file_uploader(
        "Upload CSV Dataset",
        type=["csv"]
    )

    if uploaded_file is None:
        st.info("Upload a CSV file to begin.")
        st.stop()

    try:
        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.error("Uploaded dataset is empty.")
            st.stop()

    except (pd.errors.ParserError, UnicodeDecodeError, ValueError):
        st.error("Unable to read the uploaded CSV.")
        st.stop()


# ==========================================
# VALIDATION
# ==========================================

validation_report = validate_dataset(df)

if not validation_report.empty:

    st.error(
        f"{len(validation_report)} data quality issues detected."
    )

    st.dataframe(
        validation_report,
        use_container_width=True
    )

    st.download_button(
        "Download Validation Report",
        validation_report.to_csv(index=False),
        file_name="validation_report.csv",
        mime="text/csv"
    )

    st.stop()


df = prepare_dataset(df)

st.success(
    f"Dataset validated successfully: {len(df)} records."
)


# ==========================================
# PERFORMANCE CALCULATION
# ==========================================

student_summary = (
    df.groupby("student_id", as_index=False)
    .agg(
        overall_average=("assessment_average", "mean"),
        attendance_average=("attendance_pct", "mean"),
        subjects_count=("subject", "nunique")
    )
)

student_summary["performance_category"] = (
    student_summary["overall_average"]
    .apply(categorize_performance)
)


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.divider()
st.sidebar.header("Advanced Filters")

subjects = sorted(df["subject"].unique())

selected_subjects = st.sidebar.multiselect(
    "Select Subjects",
    subjects,
    default=subjects
)

if not selected_subjects:
    st.warning("Select at least one subject.")
    st.stop()


subject_data = df[
    df["subject"].isin(selected_subjects)
].copy()


filtered_students = (
    subject_data.groupby("student_id", as_index=False)
    .agg(
        overall_average=("assessment_average", "mean"),
        attendance_average=("attendance_pct", "mean"),
        subjects_count=("subject", "nunique")
    )
)

filtered_students["performance_category"] = (
    filtered_students["overall_average"]
    .apply(categorize_performance)
)


search_id = st.sidebar.text_input(
    "Search Student ID",
    placeholder="Example: STU001"
)

categories = [
    "Excellent",
    "Good",
    "Needs Improvement",
    "At Risk"
]

selected_categories = st.sidebar.multiselect(
    "Performance Category",
    categories,
    default=categories
)

minimum_score = float(
    filtered_students["overall_average"].min()
)

maximum_score = float(
    filtered_students["overall_average"].max()
)

score_range = st.sidebar.slider(
    "Overall Score Range",
    min_value=minimum_score,
    max_value=maximum_score,
    value=(minimum_score, maximum_score)
)

filtered_students = filtered_students[
    filtered_students["performance_category"].isin(
        selected_categories
    )
]

filtered_students = filtered_students[
    filtered_students["overall_average"].between(
        score_range[0],
        score_range[1]
    )
]

if search_id.strip():

    filtered_students = filtered_students[
        filtered_students["student_id"]
        .str.contains(search_id.strip(), case=False, na=False)
    ]


if filtered_students.empty:

    st.warning("No students match the selected filters.")
    st.stop()


selected_ids = set(filtered_students["student_id"])

analysis_df = subject_data[
    subject_data["student_id"].isin(selected_ids)
].copy()


# ==========================================
# KPI SECTION
# ==========================================

st.header("Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Students",
    len(filtered_students)
)

col2.metric(
    "Average Score",
    f"{filtered_students['overall_average'].mean():.2f}"
)

col3.metric(
    "Average Attendance",
    f"{filtered_students['attendance_average'].mean():.2f}%"
)

col4.metric(
    "Subjects",
    analysis_df["subject"].nunique()
)

st.divider()


# ==========================================
# DASHBOARD TABS
# ==========================================

overview, explorer, subjects_tab, reports = st.tabs([
    "📊 Overview",
    "👨‍🎓 Student Explorer",
    "📚 Subject Analysis",
    "📥 Reports"
])


# ==========================================
# TAB 1: OVERVIEW
# ==========================================

with overview:

    st.subheader("Performance Category Distribution")

    fig1, ax1 = plt.subplots(figsize=(9, 5))

    sns.countplot(
        data=filtered_students,
        x="performance_category",
        order=categories,
        ax=ax1
    )

    ax1.set_xlabel("Performance Category")
    ax1.set_ylabel("Number of Students")
    ax1.tick_params(axis="x", rotation=20)

    fig1.tight_layout()

    st.pyplot(fig1)
    plt.close(fig1)

    st.subheader("Score Distribution")

    fig2, ax2 = plt.subplots(figsize=(9, 5))

    sns.histplot(
        data=filtered_students,
        x="overall_average",
        bins=15,
        kde=True,
        ax=ax2
    )

    ax2.set_xlabel("Overall Average")
    ax2.set_ylabel("Student Count")

    fig2.tight_layout()

    st.pyplot(fig2)
    plt.close(fig2)

    st.subheader("Attendance vs Performance")

    if (
        len(filtered_students) >= 2
        and filtered_students["attendance_average"].nunique() > 1
    ):

        fig3, ax3 = plt.subplots(figsize=(9, 5))

        sns.regplot(
            data=filtered_students,
            x="attendance_average",
            y="overall_average",
            ax=ax3
        )

        ax3.set_xlabel("Average Attendance (%)")
        ax3.set_ylabel("Overall Average")

        fig3.tight_layout()

        st.pyplot(fig3)
        plt.close(fig3)

    else:
        st.info("Not enough variation to plot a regression line.")


# ==========================================
# TAB 2: STUDENT EXPLORER
# ==========================================

with explorer:

    st.subheader("Student Performance Explorer")

    student_table = filtered_students.sort_values(
        "overall_average",
        ascending=False
    ).copy()

    student_table.insert(
        0,
        "rank",
        student_table["overall_average"]
        .rank(method="dense", ascending=False)
        .astype(int)
    )

    st.dataframe(
        student_table.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Individual Student Details")

    available_ids = sorted(
        filtered_students["student_id"].unique()
    )

    selected_id = st.selectbox(
        "Choose Student",
        available_ids
    )

    individual_data = analysis_df[
        analysis_df["student_id"] == selected_id
    ]

    st.write(f"### Student: {selected_id}")

    st.dataframe(
        individual_data[
            ["subject"] + SCORE_COLUMNS + ["assessment_average"]
        ].round(2),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# TAB 3: SUBJECT ANALYSIS
# ==========================================

with subjects_tab:

    st.subheader("Subject-wise Comparison")

    subject_summary = (
        analysis_df.groupby("subject", as_index=False)
        .agg(
            average_score=("assessment_average", "mean"),
            average_attendance=("attendance_pct", "mean"),
            student_count=("student_id", "nunique"),
            score_std=("assessment_average", "std")
        )
        .sort_values("average_score", ascending=False)
    )

    fig4, ax4 = plt.subplots(figsize=(10, 5))

    sns.barplot(
        data=subject_summary,
        x="subject",
        y="average_score",
        ax=ax4
    )

    ax4.set_xlabel("Subject")
    ax4.set_ylabel("Average Score")
    ax4.tick_params(axis="x", rotation=25)

    fig4.tight_layout()

    st.pyplot(fig4)
    plt.close(fig4)

    st.subheader("Assessment Comparison")

    melted = analysis_df.melt(
        id_vars=["student_id", "subject"],
        value_vars=SCORE_COLUMNS,
        var_name="Assessment",
        value_name="Score"
    )

    fig5, ax5 = plt.subplots(figsize=(10, 5))

    sns.boxplot(
        data=melted,
        x="Assessment",
        y="Score",
        ax=ax5
    )

    fig5.tight_layout()

    st.pyplot(fig5)
    plt.close(fig5)

    st.subheader("Subject Statistics")

    st.dataframe(
        subject_summary.round(2),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# TAB 4: REPORTS
# ==========================================

with reports:

    st.subheader("Download Analytical Reports")

    student_csv = student_table.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Student Performance CSV",
        data=student_csv,
        file_name="student_performance_report.csv",
        mime="text/csv"
    )

    subject_csv = subject_summary.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Subject Analysis CSV",
        data=subject_csv,
        file_name="subject_analysis_report.csv",
        mime="text/csv"
    )

    validation_csv = validation_report.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Validation Report",
        data=validation_csv,
        file_name="validation_report.csv",
        mime="text/csv"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Student Performance Analytics Pro | "
    "Built with Python, Pandas, NumPy, "
    "Matplotlib, Seaborn and Streamlit."
)
