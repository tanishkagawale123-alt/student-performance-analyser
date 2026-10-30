"""
Comprehensive automated test script for Student Performance Analyzer
Verifying all requirements:
1. Launch without errors & load student_performance.csv (25 students)
2. Total students calculation
3. Subject averages & overall averages
4. Highest & lowest marks
5. Strict Pass/Fail classification (>= 35 in each subject)
6. Custom valid CSV handling
7. Missing marks & non-numeric values handling (dropped, not silently altered)
8. Invalid marks (< 0 or > 100) handling (dropped with clear warning)
9. Missing required columns handling (clear error message)
"""

from io import StringIO
import pandas as pd
from app import (
    get_sample_dataframe,
    validate_and_clean_data,
    compute_performance_metrics,
    normalize_column_names,
)


def run_tests():
    print("=" * 65)
    print("RUNNING COMPREHENSIVE VERIFICATION SUITE (student_performance.csv)")
    print("=" * 65)

    # 1. Test sample dataset loading
    df_sample = get_sample_dataframe()
    assert df_sample is not None and not df_sample.empty, "Sample dataframe is empty!"
    assert len(df_sample) == 25, f"Expected 25 students, got {len(df_sample)}"
    print(f"✅ 1. student_performance.csv loaded successfully with {len(df_sample)} records.")

    # 2. Test validation and total students count
    clean_df, err, warns = validate_and_clean_data(df_sample)
    assert err is None, f"Sample data had validation error: {err}"
    assert len(clean_df) == 25, f"Expected 25 cleaned records, got {len(clean_df)}"
    print(f"✅ 2. Validated 25 student records with normalized headers.")

    # 3. Test subject averages and overall average
    math_avg = clean_df["math_marks"].mean()
    sci_avg = clean_df["science_marks"].mean()
    cs_avg = clean_df["computer_science_marks"].mean()
    all_marks = pd.concat([clean_df["math_marks"], clean_df["science_marks"], clean_df["computer_science_marks"]])
    overall_avg = all_marks.mean()

    assert abs(math_avg - 65.92) < 0.01, f"Math average mismatch: {math_avg}"
    assert abs(sci_avg - 65.00) < 0.01, f"Science average mismatch: {sci_avg}"
    assert abs(cs_avg - 69.84) < 0.01, f"CS average mismatch: {cs_avg}"
    assert abs(overall_avg - 66.92) < 0.01, f"Overall average mismatch: {overall_avg}"

    print(f"✅ 3. Subject and overall averages calculated accurately:")
    print(f"      - Mathematics Average:    {math_avg:.2f} / 100")
    print(f"      - Science Average:        {sci_avg:.2f} / 100")
    print(f"      - Computer Science Avg:   {cs_avg:.2f} / 100")
    print(f"      - Class Overall Average:  {overall_avg:.2f}%")

    # 4. Highest and lowest marks
    high_mark = all_marks.max()
    low_mark = all_marks.min()
    processed_df = compute_performance_metrics(clean_df, threshold=35)
    high_student_avg = processed_df["average_marks"].max()
    low_student_avg = processed_df["average_marks"].min()

    assert high_mark == 98, f"Expected highest mark 98, got {high_mark}"
    assert low_mark == 18, f"Expected lowest mark 18, got {low_mark}"
    assert high_student_avg == 96.33, f"Expected highest avg 96.33, got {high_student_avg}"
    assert low_student_avg == 21.67, f"Expected lowest avg 21.67, got {low_student_avg}"

    print(f"✅ 4. Highest mark is {high_mark} (Top student avg: {high_student_avg:.2f}%).")
    print(f"      Lowest mark is {low_mark} (Lowest student avg: {low_student_avg:.2f}%).")

    # 5. Strict Pass / Fail classification (>= 35 in EACH subject)
    pass_count = (processed_df["result"] == "Pass").sum()
    fail_count = (processed_df["result"] == "Fail").sum()
    assert pass_count == 19, f"Expected 19 passed, got {pass_count}"
    assert fail_count == 6, f"Expected 6 failed, got {fail_count}"

    for _, row in processed_df[processed_df["result"] == "Fail"].iterrows():
        has_fail_mark = (row["math_marks"] < 35) or (row["science_marks"] < 35) or (row["computer_science_marks"] < 35)
        assert has_fail_mark, f"Student {row['name']} marked Fail but has all marks >= 35!"

    for _, row in processed_df[processed_df["result"] == "Pass"].iterrows():
        all_passed = (row["math_marks"] >= 35) and (row["science_marks"] >= 35) and (row["computer_science_marks"] >= 35)
        assert all_passed, f"Student {row['name']} marked Pass but has a mark < 35!"

    print(f"✅ 5. Pass/Fail classification verified:")
    print(f"      - Passed: {pass_count} students ({(pass_count/25*100):.1f}%)")
    print(f"      - Failed: {fail_count} students ({(fail_count/25*100):.1f}%)")
    print(f"      - Strict rule: Requires >= 35 in all 3 subjects.")

    # 6. Test CSV Upload with different valid dataset
    custom_valid_csv = """Student_ID,Student_Name,Mathematics,Science,Computer_Science
S001,Fictional Student A,85,90,92
S002,Fictional Student B,40,38,36
S003,Fictional Student C,30,80,90
"""
    raw_custom = pd.read_csv(StringIO(custom_valid_csv))
    clean_custom, err, warns = validate_and_clean_data(raw_custom)
    assert err is None
    assert len(clean_custom) == 3
    proc_custom = compute_performance_metrics(clean_custom, threshold=35)
    assert proc_custom.loc[proc_custom["student_id"] == "S001", "result"].iloc[0] == "Pass"
    assert proc_custom.loc[proc_custom["student_id"] == "S002", "result"].iloc[0] == "Pass"
    assert proc_custom.loc[proc_custom["student_id"] == "S003", "result"].iloc[0] == "Fail"
    print("✅ 6. Different valid CSV uploaded and processed accurately.")

    # 7. Test Missing Values & Non-numeric marks handling
    dirty_csv = """Student_ID,Student_Name,Mathematics,Science,Computer_Science
D01,Valid Student,75,80,85
D02,Missing Math,,80,85
D03,Text Marks,invalid,80,85
D04,Second Valid,50,55,60
"""
    raw_dirty = pd.read_csv(StringIO(dirty_csv))
    clean_dirty, err, warns = validate_and_clean_data(raw_dirty)
    assert err is None
    assert len(clean_dirty) == 2
    assert set(clean_dirty["student_id"]) == {"D01", "D04"}
    assert any("dropped" in w.lower() and "missing" in w.lower() for w in warns)
    print("✅ 7. Missing & non-numeric marks safely dropped (not silently altered).")

    # 8. Test Invalid marks below 0 or above 100
    oob_csv = """Student_ID,Student_Name,Mathematics,Science,Computer_Science
O01,Normal Student,70,75,80
O02,Negative Mark,-15,75,80
O03,Over 100 Mark,115,75,80
"""
    raw_oob = pd.read_csv(StringIO(oob_csv))
    clean_oob, err, warns = validate_and_clean_data(raw_oob)
    assert err is None
    assert len(clean_oob) == 1
    assert clean_oob.iloc[0]["student_id"] == "O01"
    assert any("0–100 range" in w for w in warns)
    print("✅ 8. Out-of-bounds marks (<0 or >100) dropped with clear warnings.")

    # 9. Test Missing required columns
    bad_cols_csv = """Student_ID,Student_Name,Mathematics
B01,Incomplete Student,70
"""
    raw_bad = pd.read_csv(StringIO(bad_cols_csv))
    clean_bad, err, warns = validate_and_clean_data(raw_bad)
    assert clean_bad is None
    assert "Missing required column" in err
    print("✅ 9. Missing required columns displays clear error without crashing.")

    print("=" * 65)
    print("ALL VERIFICATION TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    run_tests()
