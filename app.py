"""
Student Performance Analyzer
An Exploratory Data Analysis Dashboard for Student Academic Performance
Built with Streamlit, Pandas, and Plotly.
"""

from io import StringIO
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    /* Professional Navy Blue, Light Blue, and Slate Palette */
    :root {
        --navy-dark: #0F172A;
        --navy-primary: #1E3A8A;
        --navy-secondary: #1E293B;
        --blue-accent: #3B82F6;
        --blue-light: #EFF6FF;
        --blue-border: #BFDBFE;
        --text-primary: #0F172A;
        --text-secondary: #475569;
        --card-bg: #FFFFFF;
    }

    /* Top Dashboard Header */
    .main-header-container {
        background: linear-gradient(135deg, #1E3A8A 0%, #1E293B 100%);
        padding: 22px 28px;
        border-radius: 12px;
        margin-bottom: 20px;
        color: #FFFFFF;
        box-shadow: 0 4px 6px -1px rgba(15, 23, 42, 0.08);
    }
    .main-title {
        font-size: 2.15rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .sub-title {
        font-size: 1.02rem;
        color: #93C5FD;
        margin-top: 6px;
        margin-bottom: 0;
        font-weight: 400;
        font-style: italic;
    }

    /* KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #1E3A8A;
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        transition: transform 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 6px -1px rgba(15, 23, 42, 0.08);
    }
    .kpi-label {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748B;
        font-weight: 600;
        margin-bottom: 4px;
    }
    .kpi-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #0F172A;
    }
    .kpi-sub {
        font-size: 0.8rem;
        color: #475569;
        margin-top: 4px;
    }

    /* Subject pill cards */
    .subject-pill {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #3B82F6;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 0.92rem;
        font-weight: 500;
        color: #1E293B;
    }

    /* Analytical Insights Cards */
    .insight-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #3B82F6;
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 12px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }

    /* Report Card Box */
    .report-card {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 18px 22px;
        margin-top: 14px;
    }

    /* Tab Label Typography */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 18px;
        font-weight: 600;
        border-radius: 6px 6px 0 0;
    }

    /* Section Subheadings */
    .section-header {
        font-size: 1.25rem;
        font-weight: 700;
        color: #1E293B;
        margin-top: 8px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

PASSING_THRESHOLD = 35
SUBJECT_COLS = {
    "math_marks": "Mathematics",
    "science_marks": "Science",
    "computer_science_marks": "Computer Science",
}

DEFAULT_SUBJECT_KEYS = ["math_marks", "science_marks", "computer_science_marks"]

# ---------------------------------------------------------
# Data Loading & Validation Functions
# ---------------------------------------------------------
def get_sample_dataframe() -> pd.DataFrame:
    """Returns default sample dataset containing 25 students from student_performance.csv."""
    sample_file = os.path.join(os.path.dirname(__file__), "student_performance.csv")
    if os.path.exists(sample_file):
        try:
            return pd.read_csv(sample_file)
        except Exception:
            pass

    # Legacy fallback in case student_performance.csv is missing
    legacy_file = os.path.join(os.path.dirname(__file__), "sample_students.csv")
    if os.path.exists(legacy_file):
        try:
            return pd.read_csv(legacy_file)
        except Exception:
            pass

    # Built-in fallback in case CSV files are missing
    data = [
        {"student_id": "STU001", "name": "Aarav Sharma", "math_marks": 88, "science_marks": 92, "computer_science_marks": 95},
        {"student_id": "STU002", "name": "Aditi Patel", "math_marks": 76, "science_marks": 81, "computer_science_marks": 89},
        {"student_id": "STU003", "name": "Rohan Verma", "math_marks": 32, "science_marks": 65, "computer_science_marks": 70},
        {"student_id": "STU004", "name": "Priya Singh", "math_marks": 94, "science_marks": 89, "computer_science_marks": 92},
        {"student_id": "STU005", "name": "Vikram Malhotra", "math_marks": 58, "science_marks": 62, "computer_science_marks": 55},
        {"student_id": "STU006", "name": "Neha Gupta", "math_marks": 72, "science_marks": 30, "computer_science_marks": 68},
        {"student_id": "STU007", "name": "Kabir Joshi", "math_marks": 85, "science_marks": 78, "computer_science_marks": 82},
        {"student_id": "STU008", "name": "Ananya Iyer", "math_marks": 98, "science_marks": 95, "computer_science_marks": 96},
        {"student_id": "STU009", "name": "Rahul Nair", "math_marks": 24, "science_marks": 28, "computer_science_marks": 45},
        {"student_id": "STU010", "name": "Pooja Mehta", "math_marks": 67, "science_marks": 72, "computer_science_marks": 69},
        {"student_id": "STU011", "name": "Siddharth Rao", "math_marks": 74, "science_marks": 68, "computer_science_marks": 77},
        {"student_id": "STU012", "name": "Divya Kapoor", "math_marks": 55, "science_marks": 60, "computer_science_marks": 58},
        {"student_id": "STU013", "name": "Karan Saxena", "math_marks": 83, "science_marks": 86, "computer_science_marks": 80},
        {"student_id": "STU014", "name": "Meera Kulkarni", "math_marks": 92, "science_marks": 94, "computer_science_marks": 90},
        {"student_id": "STU015", "name": "Arjun Deshmukh", "math_marks": 48, "science_marks": 52, "computer_science_marks": 61},
        {"student_id": "STU016", "name": "Tanvi Chawla", "math_marks": 60, "science_marks": 55, "computer_science_marks": 29},
        {"student_id": "STU017", "name": "Varun Bhatia", "math_marks": 65, "science_marks": 70, "computer_science_marks": 68},
        {"student_id": "STU018", "name": "Ishita Sen", "math_marks": 79, "science_marks": 84, "computer_science_marks": 87},
        {"student_id": "STU019", "name": "Manish Tiwari", "math_marks": 35, "science_marks": 36, "computer_science_marks": 38},
        {"student_id": "STU020", "name": "Kavya Reddy", "math_marks": 91, "science_marks": 88, "computer_science_marks": 94},
        {"student_id": "STU021", "name": "Sameer Khan", "math_marks": 18, "science_marks": 22, "computer_science_marks": 25},
        {"student_id": "STU022", "name": "Ritu Agarwal", "math_marks": 62, "science_marks": 64, "computer_science_marks": 71},
        {"student_id": "STU023", "name": "Ayush Bansal", "math_marks": 42, "science_marks": 48, "computer_science_marks": 50},
        {"student_id": "STU024", "name": "Sneha Joshi", "math_marks": 80, "science_marks": 31, "computer_science_marks": 75},
        {"student_id": "STU025", "name": "Harsh Vardhan", "math_marks": 70, "science_marks": 75, "computer_science_marks": 82},
    ]
    return pd.DataFrame(data)


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Standardizes column headers for student identification and default subjects."""
    mapping = {}
    for col in df.columns:
        clean = col.strip().lower().replace(" ", "_").replace("-", "_")
        if clean in ["student_id", "id", "roll_no", "rollno", "roll_number", "student_no", "studentid"]:
            mapping[col] = "student_id"
        elif clean in ["name", "student_name", "studentname", "full_name"]:
            mapping[col] = "name"
        elif clean in ["math_marks", "maths_marks", "mathematics", "math", "maths", "mathematics_marks", "math_mark"]:
            mapping[col] = "math_marks"
        elif clean in ["science_marks", "science", "sci", "science_mark", "sciences"]:
            mapping[col] = "science_marks"
        elif clean in [
            "computer_science_marks", "computer_science", "cs", "computer", "computerscience",
            "computer_science_mark", "comp_sci", "comp_science", "computer_marks"
        ]:
            mapping[col] = "computer_science_marks"
    return df.rename(columns=mapping)


def get_subject_display_name(col: str) -> str:
    """Returns human-readable display name for any subject key."""
    if col in SUBJECT_COLS:
        return SUBJECT_COLS[col]
    clean = col.replace("_marks", "").replace("_", " ").title()
    return clean


def detect_candidate_subjects(df: pd.DataFrame) -> list[str]:
    """Finds all candidate subject columns in the dataset (excluding identifier and calculated fields)."""
    exclude = {
        "student_id", "name", "total_marks", "average_marks", "result",
        "all_subjects_passed", "failed_subjects_count"
    }
    candidates = []
    for col in df.columns:
        col_clean = str(col).strip().lower()
        if col_clean not in exclude and not col_clean.endswith("_pass"):
            candidates.append(col)
    return candidates


def validate_and_clean_data(
    raw_df: pd.DataFrame,
    subject_cols: list[str] = None,
    missing_strategy: str = "drop",
    return_summary: bool = False,
):
    """
    Validates the dataset, flags and excludes out-of-range marks (0-100),
    handles missing values via removal or mean imputation, and builds a cleaning summary.
    
    Parameters:
        raw_df: Input DataFrame.
        subject_cols: List of subject columns to validate. Defaults to detected subjects.
        missing_strategy: 'drop' (remove rows with missing marks) or 'impute' (mean imputation).
        return_summary: If True, returns (df, error, warnings, summary). If False, returns (df, error, warnings).
    """
    if raw_df is None or raw_df.empty:
        err = "The uploaded dataset is empty."
        return (None, err, [], {}) if return_summary else (None, err, [])

    df = normalize_column_names(raw_df.copy())

    # 1. Check for identifier columns
    missing_ident = []
    if "student_id" not in df.columns:
        missing_ident.append("Student ID")
    if "name" not in df.columns:
        missing_ident.append("Student Name")

    if missing_ident:
        msg = f"Missing required identifier column(s): **{', '.join(missing_ident)}**. Please ensure your CSV includes Student ID and Student Name."
        return (None, msg, [], {}) if return_summary else (None, msg, [])

    # 2. Determine subject columns
    candidate_subjects = detect_candidate_subjects(df)
    if subject_cols is None:
        # Default: if math, science, cs exist, use them; otherwise use all candidates
        defaults = [c for c in DEFAULT_SUBJECT_KEYS if c in df.columns]
        subject_cols = defaults if defaults else candidate_subjects

    if not subject_cols:
        msg = "No usable subject columns found. Please ensure your CSV contains at least one subject with numeric marks."
        return (None, msg, [], {}) if return_summary else (None, msg, [])

    missing_subjs = [s for s in subject_cols if s not in df.columns]
    if missing_subjs:
        msg = f"Selected subject column(s) not found in dataset: **{', '.join(missing_subjs)}**."
        return (None, msg, [], {}) if return_summary else (None, msg, [])

    warnings = []
    original_row_count = len(df)

    # 3. Check and drop blank student IDs or names (Rule: Never impute ID or Name)
    empty_identity = (
        df["student_id"].isna()
        | df["name"].isna()
        | (df["student_id"].astype(str).str.strip() == "")
        | (df["name"].astype(str).str.strip() == "")
        | (df["name"].astype(str).str.lower() == "nan")
    )
    dropped_ident_count = int(empty_identity.sum())
    if dropped_ident_count > 0:
        warnings.append(f"Dropped {dropped_ident_count} row(s) with blank or missing student identification.")
        df = df[~empty_identity].copy()

    if df.empty:
        msg = "No valid records left after removing rows with missing student IDs or names."
        return (None, msg, warnings, {}) if return_summary else (None, msg, warnings)

    # Clean student ID and Name formatting
    df["student_id"] = df["student_id"].astype(str).str.strip()
    df["name"] = df["name"].astype(str).str.strip()

    # 4. Convert subject marks to numeric (invalid text becomes NaN)
    for col in subject_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 5. Handle out-of-range marks (strictly < 0 or > 100)
    # Rule: Keep out-of-range validation separate from missing-value handling.
    oob_details = []
    oob_mask = pd.Series(False, index=df.index)

    for col in subject_cols:
        disp_name = get_subject_display_name(col)
        col_oob = (df[col] < 0) | (df[col] > 100)
        if col_oob.any():
            for idx, val in df.loc[col_oob, col].items():
                s_name = df.loc[idx, "name"]
                s_id = df.loc[idx, "student_id"]
                oob_details.append(f"Student '{s_name}' ({s_id}): {disp_name} mark is {val} (outside valid 0–100 range).")
            oob_mask = oob_mask | col_oob

    dropped_oob_count = int(oob_mask.sum())
    if dropped_oob_count > 0:
        warnings.append(
            f"Excluded {dropped_oob_count} row(s) containing invalid marks outside the 0–100 range. "
            "Invalid marks were NOT converted or imputed."
        )
        df = df[~oob_mask].copy()

    if df.empty:
        msg = "No valid records remaining after excluding rows with invalid out-of-range marks (< 0 or > 100)."
        return (None, msg, warnings, {}) if return_summary else (None, msg, warnings)

    # 6. Handle Missing Marks on the remaining valid-range rows
    missing_mask = df[subject_cols].isna().any(axis=1)
    rows_with_missing = int(missing_mask.sum())
    imputed_details = {}
    values_imputed_count = 0
    rows_removed_due_to_missing = 0

    if missing_strategy in ["impute", "mean"]:
        # Option B: Mean imputation
        # Rule: If a subject has no valid values to calculate a mean, show clear error instead of guessing.
        for col in subject_cols:
            disp_name = get_subject_display_name(col)
            valid_marks = df[col].dropna()
            nan_count = int(df[col].isna().sum())

            if nan_count > 0:
                if valid_marks.empty:
                    msg = f"Subject '{disp_name}' has no valid values in the 0–100 range to calculate a mean. Cannot perform mean imputation."
                    return (None, msg, warnings, {}) if return_summary else (None, msg, warnings)

                subj_mean = round(float(valid_marks.mean()), 2)
                df[col] = df[col].fillna(subj_mean)
                values_imputed_count += nan_count
                imputed_details[disp_name] = {"count": nan_count, "mean": subj_mean}

        if values_imputed_count > 0:
            warnings.append(
                f"Imputed {values_imputed_count} missing mark(s) across {len(imputed_details)} subject(s) using the mean of valid scores."
            )
    else:
        # Option A: Remove rows with missing marks (Default)
        if rows_with_missing > 0:
            rows_removed_due_to_missing = rows_with_missing
            warnings.append(f"Dropped {rows_with_missing} row(s) containing missing or non-numeric marks.")
            df = df[~missing_mask].copy()

    if df.empty:
        msg = "No valid records remaining after removing rows with missing marks."
        return (None, msg, warnings, {}) if return_summary else (None, msg, warnings)

    cleaned_df = df.reset_index(drop=True)

    # 7. Construct Data-Cleaning Summary
    summary = {
        "original_rows": original_row_count,
        "blank_identity_rows": dropped_ident_count,
        "out_of_bounds_rows": dropped_oob_count,
        "out_of_bounds_details": oob_details,
        "rows_with_missing_marks": rows_with_missing,
        "imputation_strategy": "Mean Imputation" if missing_strategy in ["impute", "mean"] else "Remove Rows",
        "rows_removed_due_to_missing": rows_removed_due_to_missing,
        "values_imputed_count": values_imputed_count,
        "imputed_details": imputed_details,
        "final_valid_rows": len(cleaned_df),
        "selected_subjects": [get_subject_display_name(c) for c in subject_cols],
    }
    cleaned_df.attrs["cleaning_summary"] = summary

    if return_summary:
        return cleaned_df, None, warnings, summary
    return cleaned_df, None, warnings


def compute_performance_metrics(
    df: pd.DataFrame,
    threshold: int = PASSING_THRESHOLD,
    subject_cols: list[str] = None,
) -> pd.DataFrame:
    """
    Computes total marks, average marks, per-subject pass flags, and overall Result.
    A student passes overall ONLY if ALL selected subject marks meet the passing threshold (>= 35).
    """
    if df is None or df.empty:
        return pd.DataFrame()

    df = df.copy()

    # Determine subjects if not supplied
    if subject_cols is None:
        defaults = [c for c in DEFAULT_SUBJECT_KEYS if c in df.columns]
        subject_cols = defaults if defaults else detect_candidate_subjects(df)

    if not subject_cols:
        return pd.DataFrame()

    num_subjects = len(subject_cols)
    df["total_marks"] = df[subject_cols].sum(axis=1)
    df["average_marks"] = (df["total_marks"] / float(num_subjects)).round(2)

    pass_flags = []
    for col in subject_cols:
        pass_col_name = f"{col}_pass"
        df[pass_col_name] = df[col] >= threshold
        pass_flags.append(pass_col_name)

    # Overall pass requires meeting threshold in ALL selected subjects
    df["all_subjects_passed"] = df[pass_flags].all(axis=1)
    df["result"] = df["all_subjects_passed"].apply(lambda p: "Pass" if p else "Fail")
    df["failed_subjects_count"] = (~df[pass_flags]).sum(axis=1)

    return df


# ---------------------------------------------------------
# UI Component Functions
# ---------------------------------------------------------
def render_header():
    """Renders the top branding header with Title & Subtitle."""
    st.markdown(
        """
        <div class="main-header-container">
            <h1 class="main-title">Student Performance Analyzer</h1>
            <p class="sub-title">An Exploratory Data Analysis Dashboard for Student Academic Performance</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_cleaning_summary_banner(summary: dict):
    """Renders data cleaning summary metrics and transparency badges."""
    if not summary:
        return

    has_actions = (
        summary.get("out_of_bounds_rows", 0) > 0
        or summary.get("rows_with_missing_marks", 0) > 0
        or summary.get("blank_identity_rows", 0) > 0
        or summary.get("values_imputed_count", 0) > 0
    )

    with st.expander("🧹 Data Cleaning & Preprocessing Report", expanded=has_actions):
        sc1, sc2, sc3, sc4 = st.columns(4)
        with sc1:
            st.metric("Original Uploaded Rows", summary.get("original_rows", 0))
        with sc2:
            st.metric("Missing-Marks Action", summary.get("imputation_strategy", "Remove"))
        with sc3:
            if summary.get("imputation_strategy") == "Mean Imputation":
                st.metric("Values Imputed", f"{summary.get('values_imputed_count', 0)} marks")
            else:
                st.metric("Missing-Mark Rows Removed", summary.get("rows_removed_due_to_missing", 0))
        with sc4:
            st.metric("Final Valid Records", summary.get("final_valid_rows", 0))

        # Details of Imputation
        if summary.get("imputed_details"):
            st.markdown("<b>Imputed Values Breakdown:</b>", unsafe_allow_html=True)
            for s_name, data in summary["imputed_details"].items():
                st.markdown(f"- <b>{s_name}</b>: Filled <b>{data['count']}</b> missing cell(s) using subject mean = <b>{data['mean']:.2f}</b>")

        # Details of Excluded Out-of-Range Records
        if summary.get("out_of_bounds_details"):
            st.markdown("<b>Excluded Out-of-Range Marks (< 0 or > 100):</b>", unsafe_allow_html=True)
            for detail in summary["out_of_bounds_details"]:
                st.markdown(f"- ⚠️ {detail}")


def render_kpis(df: pd.DataFrame, subject_cols: list[str]):
    """Renders the top summary KPI metrics across selected subjects."""
    if df is None or df.empty or not subject_cols:
        st.warning("No data available to calculate KPI cards.")
        return

    total_students = len(df)
    class_avg = df["average_marks"].mean()

    # Across all selected subject marks
    all_marks = pd.concat([df[c] for c in subject_cols])
    highest_mark = all_marks.max()
    lowest_mark = all_marks.min()
    highest_student_avg = df["average_marks"].max()
    lowest_student_avg = df["average_marks"].min()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">👥 Total Students</div>
                <div class="kpi-value">{total_students}</div>
                <div class="kpi-sub">Active records analyzed</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">📊 Average Marks</div>
                <div class="kpi-value">{class_avg:.2f}%</div>
                <div class="kpi-sub">Overall class performance</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">🏆 Highest Marks</div>
                <div class="kpi-value">{highest_mark:.0f} <span style="font-size:1rem;color:#10B981;">/ 100</span></div>
                <div class="kpi-sub">Top student avg: <b>{highest_student_avg:.2f}%</b></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">⚠️ Lowest Marks</div>
                <div class="kpi-value">{lowest_mark:.0f} <span style="font-size:1rem;color:#EF4444;">/ 100</span></div>
                <div class="kpi-sub">Lowest student avg: <b>{lowest_student_avg:.2f}%</b></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_pass_fail_summary(df: pd.DataFrame, threshold: int, subject_cols: list[str]):
    """Renders the pass/fail breakdown banner."""
    if df is None or df.empty or not subject_cols:
        return

    passed_count = (df["result"] == "Pass").sum()
    failed_count = (df["result"] == "Fail").sum()
    total = len(df)
    pass_pct = (passed_count / total * 100) if total > 0 else 0
    subject_names = [get_subject_display_name(c) for c in subject_cols]

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([1.5, 1, 1, 1])
    with c1:
        st.markdown(
            f"**Passing Rule:** Minimum **{threshold} marks** in **{', '.join(subject_names)}**."
        )
    with c2:
        st.metric(label="Passed Overall", value=f"{passed_count}", delta=f"{pass_pct:.1f}% Pass Rate")
    with c3:
        st.metric(label="Failed Overall", value=f"{failed_count}", delta=f"{(100-pass_pct):.1f}% Fail Rate", delta_color="inverse")
    with c4:
        st.metric(label="Passing Cutoff", value=f"{threshold} / 100")


def render_pass_fail_chart(df: pd.DataFrame):
    """Renders the pass/fail donut distribution chart."""
    if df is None or df.empty:
        return

    pass_counts = df["result"].value_counts().reset_index()
    pass_counts.columns = ["Result", "Count"]

    fig = px.pie(
        pass_counts,
        names="Result",
        values="Count",
        title="<b>Overall Qualification Ratio</b>",
        color="Result",
        color_discrete_map={"Pass": "#1E3A8A", "Fail": "#EF4444"},
        hole=0.55,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        insidetextorientation="radial",
        marker=dict(line=dict(color="#FFFFFF", width=2)),
    )
    fig.update_layout(
        height=380,
        margin=dict(t=50, b=30, l=20, r=20),
        legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_overview_distribution_chart(df: pd.DataFrame, threshold: int):
    """Renders overall student average marks distribution on the overview tab."""
    if df is None or df.empty:
        return

    fig = px.histogram(
        df,
        x="average_marks",
        nbins=10,
        title="<b>Overall Marks Distribution (Student Averages)</b>",
        labels={"average_marks": "Average Score (%)", "count": "Student Count"},
        color_discrete_sequence=["#3B82F6"],
    )
    fig.add_vline(
        x=threshold,
        line_dash="dash",
        line_color="#DC2626",
        annotation_text=f"Cutoff ({threshold})",
        annotation_position="top left",
    )
    fig.update_layout(
        height=380,
        margin=dict(t=50, b=40, l=30, r=20),
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        xaxis=dict(gridcolor="#E2E8F0"),
        yaxis=dict(gridcolor="#E2E8F0", title="Number of Students"),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_student_avg_chart(df: pd.DataFrame, threshold: int, subject_cols: list[str]):
    """Bar chart showing each student's average marks with color coding."""
    if df is None or df.empty or not subject_cols:
        st.info("No student records available for chart.")
        return

    sorted_df = df.sort_values(by="average_marks", ascending=False).copy()

    fig = px.bar(
        sorted_df,
        x="name",
        y="average_marks",
        color="result",
        color_discrete_map={"Pass": "#1E3A8A", "Fail": "#EF4444"},
        title="<b>Student-Wise Average Marks</b>",
        labels={"name": "Student Name", "average_marks": "Average Marks (%)", "result": "Status"},
        text="average_marks",
        hover_data=["student_id"] + subject_cols,
    )

    fig.add_hline(
        y=threshold,
        line_dash="dot",
        line_color="#DC2626",
        annotation_text=f"Pass Threshold ({threshold}%)",
        annotation_position="bottom right",
    )

    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(
        xaxis_tickangle=-45,
        margin=dict(t=50, b=90, l=40, r=20),
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        height=450,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(gridcolor="#E2E8F0", title="Student Name"),
        yaxis=dict(gridcolor="#E2E8F0", title="Average Marks (%)", range=[0, 105]),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_subject_comparison_chart(df: pd.DataFrame, subject_cols: list[str]):
    """Subject-wise comparison chart showing Average, Max, and Min marks per subject."""
    if df is None or df.empty or not subject_cols:
        st.info("No records available for subject comparison.")
        return

    subjects = [get_subject_display_name(k) for k in subject_cols]
    avg_scores = [df[k].mean() for k in subject_cols]
    max_scores = [df[k].max() for k in subject_cols]
    min_scores = [df[k].min() for k in subject_cols]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Average Marks",
        x=subjects,
        y=avg_scores,
        marker_color="#1E3A8A",
        text=[f"{v:.1f}" for v in avg_scores],
        textposition="auto",
    ))
    fig.add_trace(go.Bar(
        name="Highest Marks",
        x=subjects,
        y=max_scores,
        marker_color="#3B82F6",
        text=[f"{v:.0f}" for v in max_scores],
        textposition="auto",
    ))
    fig.add_trace(go.Bar(
        name="Lowest Marks",
        x=subjects,
        y=min_scores,
        marker_color="#94A3B8",
        text=[f"{v:.0f}" for v in min_scores],
        textposition="auto",
    ))

    fig.update_layout(
        barmode="group",
        title="<b>Subject-Wise Marks Comparison (Average vs Highest vs Lowest)</b>",
        yaxis_title="Marks (Out of 100)",
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        height=430,
        margin=dict(t=60, b=40, l=40, r=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(gridcolor="#E2E8F0"),
        yaxis=dict(gridcolor="#E2E8F0", range=[0, 110]),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_marks_distribution_chart(df: pd.DataFrame, threshold: int, subject_cols: list[str]):
    """Histogram showing mark distribution across selected subjects."""
    if df is None or df.empty or not subject_cols:
        st.info("No records available for histogram distribution.")
        return

    melted = df.melt(
        id_vars=["student_id", "name"],
        value_vars=subject_cols,
        var_name="Subject_Key",
        value_name="Marks",
    )
    melted["Subject"] = melted["Subject_Key"].apply(get_subject_display_name)

    fig = px.histogram(
        melted,
        x="Marks",
        color="Subject",
        nbins=10,
        barmode="overlay",
        opacity=0.7,
        title="<b>Distribution of Student Marks Across Selected Subjects</b>",
        labels={"Marks": "Score Range (Marks)", "count": "Frequency"},
        color_discrete_sequence=["#1E3A8A", "#3B82F6", "#60A5FA", "#93C5FD", "#818CF8"],
    )

    fig.add_vline(
        x=threshold,
        line_dash="dash",
        line_color="#DC2626",
        annotation_text=f"Passing Cutoff ({threshold})",
        annotation_position="top left",
    )

    fig.update_layout(
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        height=410,
        margin=dict(t=50, b=40, l=40, r=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(gridcolor="#E2E8F0", title="Marks Range (0 - 100)"),
        yaxis=dict(gridcolor="#E2E8F0", title="Count of Scores"),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_insights(df: pd.DataFrame, threshold: int, subject_cols: list[str]):
    """Displays analytical insights derived from data mining on the active dataset."""
    if df is None or df.empty or not subject_cols:
        return

    st.markdown('<div class="section-header">💡 Analytical Data Mining Insights</div>', unsafe_allow_html=True)

    # 1. Top Performing Student(s) (handles ties safely)
    max_avg = df["average_marks"].max()
    top_students = df[df["average_marks"] == max_avg]

    # 2. Subject averages to find strongest and weakest subject
    subject_means = {get_subject_display_name(c): df[c].mean() for c in subject_cols}
    strongest_subject = max(subject_means, key=subject_means.get)
    weakest_subject = min(subject_means, key=subject_means.get)

    # 3. Students needing academic support
    failed_df = df[df["result"] == "Fail"]

    # 4. Distinction count (>= 75% average and all passed)
    distinction_df = df[(df["average_marks"] >= 75) & (df["result"] == "Pass")]
    distinction_count = len(distinction_df)
    distinction_pct = (distinction_count / len(df) * 100) if len(df) > 0 else 0

    c1, c2 = st.columns(2)

    with c1:
        if len(top_students) == 1:
            top_s = top_students.iloc[0]
            scores_str = ", ".join([f"{get_subject_display_name(c)}: {top_s[c]:.0f}" for c in subject_cols])
            topper_text = (
                f"<b>{top_s['name']}</b> ({top_s['student_id']}) leads the class with an outstanding average of "
                f"<b>{top_s['average_marks']:.2f}%</b> ({scores_str})."
            )
        else:
            topper_names = ", ".join(top_students["name"].tolist())
            topper_text = f"Joint class toppers tied at <b>{max_avg:.2f}%</b>: <b>{topper_names}</b>."

        st.markdown(
            f"""
            <div class="insight-card">
                <strong>🥇 Class Topper:</strong> {topper_text}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="insight-card">
                <strong>📈 Subject Strength:</strong> <b>{strongest_subject}</b> recorded the highest class average 
                at <b>{subject_means[strongest_subject]:.2f}</b> marks.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="insight-card">
                <strong>🌟 Distinction Achievers:</strong> <b>{distinction_count}</b> student(s) ({distinction_pct:.1f}%) 
                achieved <b>75% or higher</b> with passing marks in every subject.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="insight-card" style="border-left-color: #F59E0B;">
                <strong>📉 Area for Improvement:</strong> <b>{weakest_subject}</b> has the lowest class average 
                (<b>{subject_means[weakest_subject]:.2f}</b> marks). Targeted revision is recommended.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if len(failed_df) > 0:
            failed_names = []
            for _, row in failed_df.iterrows():
                fails = []
                for c in subject_cols:
                    if row[c] < threshold:
                        fails.append(f"{get_subject_display_name(c)}: {row[c]:.0f}")
                failed_names.append(f"• <b>{row['name']}</b> ({', '.join(fails)})")

            fails_str = "<br>".join(failed_names)
            st.markdown(
                f"""
                <div class="insight-card" style="border-left-color: #EF4444;">
                    <strong>⚠️ Academic Intervention Needed ({len(failed_df)} Students):</strong><br>
                    {fails_str}
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="insight-card" style="border-left-color: #10B981;">
                    <strong>🎉 Perfect Pass Rate:</strong> 100% of students cleared all subjects above the threshold.
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_dataset_table(df: pd.DataFrame, subject_cols: list[str]):
    """Displays the interactive data table with filters and download options."""
    if df is None or df.empty or not subject_cols:
        st.info("No records to display in table.")
        return

    # Filter controls
    f_col1, f_col2 = st.columns([2, 1])
    with f_col1:
        search_query = st.text_input("🔍 Search by student name or ID:", "").strip().lower()
    with f_col2:
        status_filter = st.selectbox("Filter by Result:", ["All", "Pass", "Fail"], key="table_status_filter")

    # Apply filters safely with regex=False to prevent regex syntax errors
    filtered_df = df.copy()
    if search_query:
        filtered_df = filtered_df[
            filtered_df["name"].str.lower().str.contains(search_query, regex=False) |
            filtered_df["student_id"].str.lower().str.contains(search_query, regex=False)
        ]

    if status_filter != "All":
        filtered_df = filtered_df[filtered_df["result"] == status_filter]

    st.caption(f"Showing **{len(filtered_df)}** of **{len(df)}** student records.")

    if filtered_df.empty:
        st.info("No student records match the search or filter criteria.")
        return

    # Dynamic display columns
    display_cols = ["student_id", "name"] + subject_cols + ["total_marks", "average_marks", "result"]
    display_mapping = {
        "student_id": "Student ID",
        "name": "Name",
        "total_marks": f"Total ({len(subject_cols) * 100})",
        "average_marks": "Average (%)",
        "result": "Result",
    }
    for c in subject_cols:
        display_mapping[c] = get_subject_display_name(c)

    display_df = filtered_df[display_cols].rename(columns=display_mapping)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    # Download CSV button
    csv_buffer = StringIO()
    display_df.to_csv(csv_buffer, index=False)
    st.download_button(
        label="📥 Download Analyzed Results (CSV)",
        data=csv_buffer.getvalue(),
        file_name="student_performance_analysis.csv",
        mime="text/csv",
    )


# ---------------------------------------------------------
# Tab Sections
# ---------------------------------------------------------
def render_overview_section(df: pd.DataFrame, threshold: int, subject_cols: list[str], summary: dict = None):
    """Section 1: High-level overview, KPIs, and Class Distribution."""
    render_cleaning_summary_banner(summary)
    render_kpis(df, subject_cols=subject_cols)
    render_pass_fail_summary(df, threshold=threshold, subject_cols=subject_cols)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns([1.1, 0.9])
    with c1:
        render_overview_distribution_chart(df, threshold=threshold)
    with c2:
        render_pass_fail_chart(df)

    st.markdown("---")
    render_insights(df, threshold=threshold, subject_cols=subject_cols)


def render_subject_section(df: pd.DataFrame, threshold: int, subject_cols: list[str]):
    """Section 2: Subject Performance and Detailed Subject Drilldown."""
    st.markdown('<div class="section-header">📚 Subject-Wise Performance Analysis</div>', unsafe_allow_html=True)

    if not subject_cols:
        st.warning("Please select at least one subject column in the sidebar.")
        return

    # Top summary cards for each selected subject
    cols_per_row = min(len(subject_cols), 4)
    row_cols = st.columns(cols_per_row)

    for idx, col in enumerate(subject_cols):
        s_name = get_subject_display_name(col)
        s_avg = df[col].mean()
        with row_cols[idx % cols_per_row]:
            st.markdown(
                f"""
                <div class="subject-pill">
                    📖 <b>{s_name} Avg:</b> <span style="font-size:1.15rem; font-weight:700; color:#1E3A8A;">{s_avg:.2f}</span> / 100
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 1. Bar Chart comparing subject metrics
    render_subject_comparison_chart(df, subject_cols=subject_cols)

    st.markdown("---")
    st.markdown("#### 🔍 Subject-Specific Exploration Filter")

    # Interactive Subject Filter
    subject_choices = ["All Subjects"] + [get_subject_display_name(c) for c in subject_cols]
    subject_choice = st.selectbox(
        "Select a Subject to Analyze in Detail:",
        subject_choices,
        key="subject_selector",
    )

    if subject_choice == "All Subjects":
        render_marks_distribution_chart(df, threshold=threshold, subject_cols=subject_cols)
    else:
        # Map chosen display name back to column key
        chosen_col = None
        for c in subject_cols:
            if get_subject_display_name(c) == subject_choice:
                chosen_col = c
                break

        if chosen_col:
            subj_series = df[chosen_col]
            sc1, sc2, sc3, sc4 = st.columns(4)
            top_scorer = df.loc[subj_series.idxmax()]
            low_scorer = df.loc[subj_series.idxmin()]
            subj_passed_count = (subj_series >= threshold).sum()
            subj_pass_pct = (subj_passed_count / len(df) * 100) if len(df) > 0 else 0

            with sc1:
                st.metric(f"{subject_choice} Average", f"{subj_series.mean():.2f}")
            with sc2:
                st.metric("Subject Pass Rate", f"{subj_pass_pct:.1f}%", f"{subj_passed_count}/{len(df)} Passed")
            with sc3:
                st.metric("Highest Scorer", f"{subj_series.max():.0f}", f"{top_scorer['name']}")
            with sc4:
                st.metric("Lowest Scorer", f"{subj_series.min():.0f}", f"{low_scorer['name']}")

            # Distribution for selected subject
            fig = px.histogram(
                df,
                x=chosen_col,
                nbins=8,
                title=f"<b>Score Distribution for {subject_choice}</b>",
                labels={chosen_col: f"{subject_choice} Marks", "count": "Student Count"},
                color_discrete_sequence=["#1E3A8A"],
            )
            fig.add_vline(
                x=threshold,
                line_dash="dash",
                line_color="#DC2626",
                annotation_text=f"Passing Cutoff ({threshold})",
                annotation_position="top left",
            )
            fig.update_layout(
                plot_bgcolor="#F8FAFC",
                paper_bgcolor="#FFFFFF",
                height=380,
                margin=dict(t=50, b=40, l=40, r=20),
                xaxis=dict(gridcolor="#E2E8F0", range=[0, 105]),
                yaxis=dict(gridcolor="#E2E8F0"),
            )
            st.plotly_chart(fig, use_container_width=True)


def render_student_section(df: pd.DataFrame, threshold: int, subject_cols: list[str]):
    """Section 3: Student Analysis with Filters and Individual Profile Card."""
    st.markdown('<div class="section-header">👨‍🎓 Student-Level Academic Performance</div>', unsafe_allow_html=True)

    if not subject_cols:
        st.warning("Please select at least one subject column in the sidebar.")
        return

    # Interactive Filters for Student View
    fc1, fc2 = st.columns([1, 1])
    with fc1:
        status_filter = st.radio(
            "Filter Students by Academic Result:",
            ["All Students", "Passed Only", "Failed Only"],
            horizontal=True,
            key="student_chart_status_filter",
        )
    with fc2:
        sort_by = st.selectbox(
            "Sort Order:",
            ["Highest Average First", "Lowest Average First", "Student Name (A-Z)", "Student ID"],
            key="student_sort_selector",
        )

    # Apply chart filtering safely
    chart_df = df.copy()
    if status_filter == "Passed Only":
        chart_df = chart_df[chart_df["result"] == "Pass"]
    elif status_filter == "Failed Only":
        chart_df = chart_df[chart_df["result"] == "Fail"]

    if sort_by == "Highest Average First":
        chart_df = chart_df.sort_values(by="average_marks", ascending=False)
    elif sort_by == "Lowest Average First":
        chart_df = chart_df.sort_values(by="average_marks", ascending=True)
    elif sort_by == "Student Name (A-Z)":
        chart_df = chart_df.sort_values(by="name", ascending=True)
    elif sort_by == "Student ID":
        chart_df = chart_df.sort_values(by="student_id", ascending=True)

    if chart_df.empty:
        st.info("No students found matching the selected filter criteria.")
    else:
        render_student_avg_chart(chart_df, threshold=threshold, subject_cols=subject_cols)

    st.markdown("---")
    st.markdown("#### 🔎 Individual Student Report Card Inspection")

    student_names = df["name"].tolist()
    selected_name = st.selectbox("Select a Student to View Detailed Report Card:", student_names, key="student_lookup")

    if selected_name:
        s_data = df[df["name"] == selected_name].iloc[0]
        result_color = "#1E3A8A" if s_data["result"] == "Pass" else "#EF4444"
        badge_label = "✅ PASS" if s_data["result"] == "Pass" else "❌ FAIL"

        # Dynamically build subject score boxes
        subject_chips_html = ""
        for col in subject_cols:
            s_name = get_subject_display_name(col).upper()
            mark_val = s_data[col]
            is_pass = mark_val >= threshold
            status_txt = "Pass" if is_pass else "Needs Retest"
            color = "#10B981" if is_pass else "#EF4444"

            subject_chips_html += f"""
            <div style="background:#FFFFFF; border:1px solid #E2E8F0; padding:10px 14px; border-radius:6px; text-align:center;">
                <div style="font-size:0.75rem; color:#64748B; font-weight:600;">{s_name}</div>
                <div style="font-size:1.35rem; font-weight:700; color:{color};">{mark_val:.0f}</div>
                <div style="font-size:0.75rem; color:{color};">{status_txt}</div>
            </div>
            """

        max_total = len(subject_cols) * 100
        st.markdown(
            f"""
            <div class="report-card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                    <div>
                        <h3 style="margin:0; color:#0F172A;">{s_data['name']}</h3>
                        <span style="color:#64748B; font-size:0.9rem;">Student ID: <b>{s_data['student_id']}</b></span>
                    </div>
                    <div style="background:{result_color}; color:#FFFFFF; padding:6px 14px; border-radius:20px; font-weight:700; font-size:0.95rem;">
                        {badge_label}
                    </div>
                </div>
                <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap:12px; margin-top:10px;">
                    {subject_chips_html}
                    <div style="background:#FFFFFF; border:1px solid #E2E8F0; padding:10px 14px; border-radius:6px; text-align:center;">
                        <div style="font-size:0.75rem; color:#64748B; font-weight:600;">TOTAL MARKS</div>
                        <div style="font-size:1.35rem; font-weight:700; color:#0F172A;">{s_data['total_marks']:.0f} <span style="font-size:0.8rem; color:#64748B;">/ {max_total}</span></div>
                        <div style="font-size:0.75rem; color:#64748B;">Aggregate</div>
                    </div>
                    <div style="background:#FFFFFF; border:1px solid #E2E8F0; padding:10px 14px; border-radius:6px; text-align:center;">
                        <div style="font-size:0.75rem; color:#64748B; font-weight:600;">AVERAGE (%)</div>
                        <div style="font-size:1.35rem; font-weight:700; color:#1E3A8A;">{s_data['average_marks']:.2f}%</div>
                        <div style="font-size:0.75rem; color:#64748B;">Percentage</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_explorer_section(df: pd.DataFrame, subject_cols: list[str]):
    """Section 4: Dataset Explorer with Search, Filters, and Summary Statistics."""
    st.markdown('<div class="section-header">📋 Dataset Explorer</div>', unsafe_allow_html=True)
    render_dataset_table(df, subject_cols=subject_cols)

    with st.expander("📊 View Descriptive Summary Statistics (EDA)", expanded=False):
        num_cols = subject_cols + ["total_marks", "average_marks"]
        stats_df = df[num_cols].describe().T[["count", "mean", "std", "min", "50%", "max"]].rename(
            columns={"count": "Count", "mean": "Mean", "std": "Std Dev", "min": "Min", "50%": "Median", "max": "Max"}
        )
        st.dataframe(stats_df.round(2), use_container_width=True)


# ---------------------------------------------------------
# Main Application Flow
# ---------------------------------------------------------
def main():
    render_header()

    # Sidebar Controls
    st.sidebar.title("🎓 Control Panel")
    st.sidebar.markdown("Upload student marks or inspect the default dataset.")

    uploaded_file = st.sidebar.file_uploader(
        "Upload Student Marks CSV",
        type=["csv"],
        help="Upload a CSV with student identifiers and numeric subject marks.",
    )

    st.sidebar.markdown("### 🧹 Data Cleaning Settings")
    missing_strategy_choice = st.sidebar.radio(
        "Missing Values Handling:",
        [
            "Remove rows with missing marks",
            "Fill missing marks using subject mean",
        ],
        index=0,
        help="Choose whether to drop rows containing missing marks or impute them using the mean of valid scores.",
    )
    missing_strategy = "impute" if "mean" in missing_strategy_choice.lower() else "drop"

    threshold = st.sidebar.slider(
        "Passing Threshold (Marks per subject)",
        min_value=25,
        max_value=50,
        value=PASSING_THRESHOLD,
        step=1,
        help="Students must meet or exceed this mark in all selected subjects to pass.",
    )

    # 1. Determine raw data source
    raw_df = None
    data_source_label = ""
    if uploaded_file is not None:
        try:
            raw_df = pd.read_csv(uploaded_file)
            data_source_label = f"Uploaded File: '{uploaded_file.name}'"
        except Exception as e:
            st.error(f"❌ Failed to parse uploaded CSV: {e}")
            raw_df = get_sample_dataframe()
            data_source_label = "Default Dataset (Fallback)"
    else:
        raw_df = get_sample_dataframe()
        data_source_label = "Default Dataset (student_performance.csv)"

    if raw_df is None or raw_df.empty:
        st.error("❌ The dataset is empty. Please upload a valid CSV file.")
        return

    # 2. Detect candidate subjects from dataset
    normalized_preview = normalize_column_names(raw_df.copy())
    candidate_subjects = detect_candidate_subjects(normalized_preview)

    if not candidate_subjects:
        st.error(
            "❌ No usable subject columns found in the dataset. "
            "Please ensure your CSV contains at least one subject with numeric marks."
        )
        return

    # Determine default selected subjects
    default_selection = [c for c in DEFAULT_SUBJECT_KEYS if c in candidate_subjects]
    if not default_selection:
        default_selection = candidate_subjects[:min(3, len(candidate_subjects))]

    st.sidebar.markdown("### 📚 Subject Selection")
    selected_subjects = st.sidebar.multiselect(
        "Select Subject Columns to Analyze:",
        options=candidate_subjects,
        default=default_selection,
        format_func=get_subject_display_name,
        help="Select which numeric columns represent subjects for analysis.",
    )

    if not selected_subjects:
        st.warning("⚠️ Please select at least one subject column in the sidebar to begin analysis.")
        return

    # Downloadable Sample CSV Template in Sidebar
    sample_raw = get_sample_dataframe()
    sample_csv_text = sample_raw.to_csv(index=False)
    st.sidebar.download_button(
        label="📄 Download Sample CSV Template",
        data=sample_csv_text,
        file_name="student_performance_template.csv",
        mime="text/csv",
        help="Use this template structure if you want to upload your own student data.",
    )

    st.sidebar.markdown("---")
    st.sidebar.info(
        f"**Active Configuration:**\n"
        f"- Data: {data_source_label}\n"
        f"- Subjects: {', '.join([get_subject_display_name(c) for c in selected_subjects])}\n"
        f"- Passing Rule: >= {threshold} marks in each subject"
    )

    # 3. Clean and Validate Data
    cleaned_df, error_msg, warnings, summary = validate_and_clean_data(
        raw_df,
        subject_cols=selected_subjects,
        missing_strategy=missing_strategy,
        return_summary=True,
    )

    if error_msg:
        st.error(f"❌ Data Validation Error: {error_msg}")
        if uploaded_file is not None:
            st.info("Falling back to default sample dataset (student_performance.csv).")
            cleaned_df, _, _, summary = validate_and_clean_data(
                get_sample_dataframe(),
                subject_cols=[c for c in DEFAULT_SUBJECT_KEYS if c in normalize_column_names(get_sample_dataframe()).columns],
                missing_strategy=missing_strategy,
                return_summary=True,
            )
            selected_subjects = [c for c in DEFAULT_SUBJECT_KEYS if c in cleaned_df.columns]
        else:
            return

    if cleaned_df is None or cleaned_df.empty:
        st.error("❌ No valid student records remaining after data cleaning.")
        return

    # Display cleaning warnings if any
    for w in warnings:
        st.sidebar.warning(f"⚠️ {w}")

    # 4. Compute Student Metrics Dynamically
    processed_df = compute_performance_metrics(
        cleaned_df,
        threshold=threshold,
        subject_cols=selected_subjects,
    )

    # 5. Main Dashboard Organized into 4 Clear Sections
    tab_overview, tab_subjects, tab_students, tab_explorer = st.tabs([
        "📊 1. Overview",
        "📚 2. Subject Performance",
        "👨‍🎓 3. Student Analysis",
        "📋 4. Dataset Explorer",
    ])

    with tab_overview:
        render_overview_section(processed_df, threshold=threshold, subject_cols=selected_subjects, summary=summary)

    with tab_subjects:
        render_subject_section(processed_df, threshold=threshold, subject_cols=selected_subjects)

    with tab_students:
        render_student_section(processed_df, threshold=threshold, subject_cols=selected_subjects)

    with tab_explorer:
        render_explorer_section(processed_df, subject_cols=selected_subjects)


if __name__ == "__main__":
    main()
