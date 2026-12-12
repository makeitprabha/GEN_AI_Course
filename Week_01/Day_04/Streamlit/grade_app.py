from dataclasses import dataclass
from typing import TypedDict
import streamlit as st


class StudentRecord(TypedDict):
    name: str
    mark: float
    grade: str


@dataclass(frozen=True)
class GradeSummary:
    count: int
    average: float | None
    highest: float | None
    lowest: float | None


def calculate_grade(mark: float) -> str:
    """Standard 0-100 grading scale (adjust cutoffs if your Day 2 scale differs)."""
    if mark >= 90:
        return "A"
    if mark >= 80:
        return "B"
    if mark >= 70:
        return "C"
    if mark >= 60:
        return "D"
    return "E"


def validate_student_input(name: str, mark: float) -> list[str]:
    """Validate name and enforce marks strictly within 0 to 100."""
    errors = []
    cleaned_name = name.strip()
    if not cleaned_name:
        errors.append("Student name cannot be empty.")
    if mark < 0 or mark > 100:
        errors.append("Mark must be between 0 and 100.")
    return errors


def init_session_state() -> None:
    """Initialize persistent session state across Streamlit reruns."""
    if "students" not in st.session_state:
        st.session_state.students = []


def compute_summary(students: list[StudentRecord]) -> GradeSummary:
    """Calculate class average, highest, and lowest marks."""
    if not students:
        return GradeSummary(count=0, average=None, highest=None, lowest=None)

    marks = [s["mark"] for s in students]
    return GradeSummary(
        count=len(marks),
        average=sum(marks) / len(marks),
        highest=max(marks),
        lowest=min(marks),
    )


def apply_clean_styles() -> None:
    """Subtle polish for spacing and metric cards without breaking Streamlit themes."""
    st.markdown(
        """
        <style>
            .block-container {
                padding-top: 2rem;
                padding-bottom: 2.5rem;
            }
            [data-testid="stMetric"] {
                background-color: rgba(128, 128, 128, 0.06);
                border: 1px solid rgba(128, 128, 128, 0.18);
                padding: 0.85rem 1rem;
                border-radius: 0.6rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.title("🎓 Student Grade Tracker")
    st.caption("Add student marks (0–100), automatically calculate grades, and track class performance across reruns.")
    st.divider()


def render_add_student_form() -> None:
    st.subheader("Add Student")
    with st.form("add_student_form", clear_on_submit=True):
        name = st.text_input(
            "Student Name",
            placeholder="e.g., Suresh Kumar",
            max_chars=80,
        )
        mark = st.number_input(
            "Mark (0 – 100)",
            min_value=0.0,
            max_value=100.0,
            value=75.0,
            step=0.5,
            help="Marks must be between 0 and 100.",
            placeholder="Mark shoudl be between 0-100"
        )
        submitted = st.form_submit_button("Add to Class", use_container_width=True, type="primary")

    if submitted:
        errors = validate_student_input(name, float(mark))
        if errors:
            for err in errors:
                st.error(err)
            return

        cleaned_name = name.strip()
        numeric_mark = round(float(mark), 2)
        st.session_state.students.append(
            {
                "name": cleaned_name,
                "mark": numeric_mark,
                "grade": calculate_grade(numeric_mark),
            }
        )
        st.success(f"Added **{cleaned_name}** ({numeric_mark:g}/100).")
        st.rerun()


def render_metrics(summary: GradeSummary) -> None:
    st.subheader("Class Summary")
    col1, col2, col3 = st.columns(3)

    if summary.average is None:
        col1.metric("Class Average", "—")
        col2.metric("Highest Mark", "—")
        col3.metric("Lowest Mark", "—")
    else:
        col1.metric("Class Average", f"{summary.average:.2f}")
        col2.metric("Highest Mark", f"{summary.highest:g}")
        col3.metric("Lowest Mark", f"{summary.lowest:g}")


def render_student_table(students) -> None:
    st.subheader(f"Students ({len(students)})")

    if not students:
        st.info("No students added yet. Use the form on the left to add your first student.")
        return

    rows_html = ""
    for s in students:
        rows_html += (
            "<tr>"
            f"<td>{s['name']}</td>"
            f"<td>{s['mark']:g}</td>"
            f"<td>{s['grade']}</td>"
            "</tr>"
        )

    table_html = f"""
    <div style="overflow-x: auto;">
        <table style="width: 100%; border-collapse: collapse; text-align: center;">
            <thead>
                <tr style="border-bottom: 1px solid rgba(128, 128, 128, 0.35);">
                    <th style="padding: 10px 14px; text-align: center;">Name</th>
                    <th style="padding: 10px 14px; text-align: center;">Mark</th>
                    <th style="padding: 10px 14px; text-align: center;">Grade</th>
                </tr>
            </thead>
            <tbody>
                {rows_html}
            </tbody>
        </table>
    </div>
    <style>
        table tbody tr {{
            border-bottom: 1px solid rgba(128, 128, 128, 0.15);
        }}
        table tbody td {{
            padding: 10px 14px;
            text-align: center !important;
        }}
    </style>
    """
    st.markdown(table_html, unsafe_allow_html=True)

    st.write("")
    if st.button("Clear All Students", type="secondary"):
        st.session_state.students = []
        st.rerun()

def main() -> None:
    st.set_page_config(
        page_title="Student Grade Tracker",
        page_icon="🎓",
        layout="wide",
    )
    apply_clean_styles()
    init_session_state()
    render_header()

    left_col, right_col = st.columns([1, 1.6], gap="large")
    with left_col:
        render_add_student_form()

    with right_col:
        summary = compute_summary(st.session_state.students)
        render_metrics(summary)
        st.write("")
        render_student_table(st.session_state.students)


if __name__ == "__main__":
    main()