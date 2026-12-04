
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "raw" / "student_performance.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs" / "charts"

# Assessment columns
SCORE_COLUMNS = [
    "assignment_score",
    "quiz_score",
    "midterm_score",
    "final_score"
]

# Visualization style
sns.set_theme(style="whitegrid")


def load_data():

    df = pd.read_csv(DATA_FILE)

    df["assessment_average"] = (
        df[SCORE_COLUMNS].mean(axis=1)
    )

    return df


def plot_subject_comparison(df):

    subject_avg = (
        df.groupby("subject")["assessment_average"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(10, 6))

    sns.barplot(
        x=subject_avg.index,
        y=subject_avg.values
    )

    plt.title("Average Performance by Subject")
    plt.xlabel("Subject")
    plt.ylabel("Average Score")

    plt.xticks(rotation=25, ha="right")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "subject_comparison.png",
        dpi=300
    )

    plt.close()


def plot_score_distribution(df):

    melted = df.melt(
        id_vars=["student_id", "subject"],
        value_vars=SCORE_COLUMNS,
        var_name="Assessment",
        value_name="Score"
    )

    plt.figure(figsize=(10, 6))

    sns.boxplot(
        data=melted,
        x="Assessment",
        y="Score"
    )

    plt.title("Distribution of Student Assessment Scores")
    plt.xlabel("Assessment Type")
    plt.ylabel("Score")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "score_distribution.png",
        dpi=300
    )

    plt.close()


def plot_attendance_relationship(df):

    student_data = (
        df.groupby("student_id", as_index=False)
        .agg(
            attendance_average=("attendance_pct", "mean"),
            performance_average=("assessment_average", "mean")
        )
    )

    plt.figure(figsize=(9, 6))

    sns.regplot(
        data=student_data,
        x="attendance_average",
        y="performance_average",
        scatter_kws={"alpha": 0.6}
    )

    plt.title("Attendance vs Academic Performance")
    plt.xlabel("Average Attendance (%)")
    plt.ylabel("Average Academic Score")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "attendance_vs_performance.png",
        dpi=300
    )

    plt.close()


def plot_correlation_heatmap(df):

    numeric_data = df[
        ["attendance_pct"] + SCORE_COLUMNS
    ]

    correlation = numeric_data.corr()

    plt.figure(figsize=(9, 7))

    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        linewidths=0.5
    )

    plt.title("Academic Performance Correlation Heatmap")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "correlation_heatmap.png",
        dpi=300
    )

    plt.close()


def generate_visualizations():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df = load_data()

    print("\n========== VISUALIZATION MODULE ==========")

    plot_subject_comparison(df)
    print("Subject comparison chart generated.")

    plot_score_distribution(df)
    print("Score distribution chart generated.")

    plot_attendance_relationship(df)
    print("Attendance relationship chart generated.")

    plot_correlation_heatmap(df)
    print("Correlation heatmap generated.")

    print("\nAll visualizations generated successfully!")

    print(f"Charts saved in: {OUTPUT_DIR}")

    print("\n========== COMPLETED ==========")


if __name__ == "__main__":
    generate_visualizations()
