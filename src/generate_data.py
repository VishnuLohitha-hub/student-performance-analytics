
import csv
import random
from pathlib import Path

# Project configuration
RANDOM_SEED = 42
NUM_STUDENTS = 100

SUBJECTS = [
    "Python",
    "Mathematics",
    "Computer Networks",
    "Statistics",
    "Database Systems"
]

OUTPUT_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "student_performance.csv"
)


def generate_dataset():

    random.seed(RANDOM_SEED)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "student_id",
        "subject",
        "attendance_pct",
        "assignment_score",
        "quiz_score",
        "midterm_score",
        "final_score"
    ]

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for student_num in range(1, NUM_STUDENTS + 1):

            student_id = f"STU{student_num:03d}"

            # Each student has a general performance level
            ability = random.gauss(72, 12)

            for subject in SUBJECTS:

                attendance = round(random.uniform(60, 100), 2)

                assignment = max(0, min(100, round(random.gauss(ability, 10))))
                quiz = max(0, min(100, round(random.gauss(ability, 12))))
                midterm = max(0, min(100, round(random.gauss(ability, 11))))
                final = max(0, min(100, round(random.gauss(ability, 13))))

                writer.writerow({
                    "student_id": student_id,
                    "subject": subject,
                    "attendance_pct": attendance,
                    "assignment_score": assignment,
                    "quiz_score": quiz,
                    "midterm_score": midterm,
                    "final_score": final
                })

    print("Dataset generated successfully!")
    print(f"Output location: {OUTPUT_FILE}")
    print(f"Total records: {NUM_STUDENTS * len(SUBJECTS)}")


if __name__ == "__main__":
    generate_dataset()
