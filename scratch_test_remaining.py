"""
Remaining test cases for Student Performance Analyzer.
Tests 4-7 from the session summary that weren't yet run.
"""
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import (
    validate_and_clean_data,
    compute_performance_metrics,
    detect_candidate_subjects,
    normalize_column_names,
    get_subject_display_name,
)

PASS = "✅ PASSED"
FAIL = "❌ FAILED"

def separator(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


# ──────────────────────────────────────────────────────────────
# TEST 4: Different subject columns (Physics, Chemistry, Biology)
# ──────────────────────────────────────────────────────────────
def test_different_subject_columns():
    separator("TEST 4: Different Subject Columns")
    df = pd.DataFrame({
        "Student_ID": ["S01", "S02", "S03", "S04"],
        "Student_Name": ["Alice", "Bob", "Charlie", "Diana"],
        "Physics": [85, 30, 70, 92],
        "Chemistry": [90, 45, 55, 88],
        "Biology": [78, 60, 40, 95],
    })

    norm = normalize_column_names(df.copy())
    candidates = detect_candidate_subjects(norm)
    print(f"  Detected candidates: {candidates}")
    
    # Should detect Physics, Chemistry, Biology (original case preserved for non-default subjects)
    expected_subjects = {"Physics", "Chemistry", "Biology"}
    found_subjects = set(candidates)
    assert expected_subjects == found_subjects, f"Expected {expected_subjects}, got {found_subjects}"
    print(f"  Subject detection: {PASS}")

    # Validate with these subjects
    cleaned, err, warns, summary = validate_and_clean_data(
        df, subject_cols=candidates, missing_strategy="drop", return_summary=True
    )
    assert err is None, f"Unexpected error: {err}"
    assert len(cleaned) == 4, f"Expected 4 rows, got {len(cleaned)}"
    print(f"  Data validation: {PASS}")

    # Compute metrics
    result_df = compute_performance_metrics(cleaned, threshold=35, subject_cols=candidates)
    assert len(result_df) == 4
    
    # Bob should fail (Physics=30 < 35)
    bob = result_df[result_df["name"] == "Bob"].iloc[0]
    assert bob["result"] == "Fail", f"Bob should Fail, got {bob['result']}"
    print(f"  Bob fails (Physics=30 < 35): {PASS}")

    # Alice, Charlie, Diana should pass
    for name in ["Alice", "Charlie", "Diana"]:
        row = result_df[result_df["name"] == name].iloc[0]
        assert row["result"] == "Pass", f"{name} should Pass, got {row['result']}"
    print(f"  Others pass correctly: {PASS}")

    # Check display names
    for c in candidates:
        dn = get_subject_display_name(c)
        print(f"    {c} -> '{dn}'")
    
    print(f"\n  TEST 4 OVERALL: {PASS}")


# ──────────────────────────────────────────────────────────────
# TEST 5: No usable subject columns
# ──────────────────────────────────────────────────────────────
def test_no_usable_subject_columns():
    separator("TEST 5: No Usable Subject Columns")
    df = pd.DataFrame({
        "Student_ID": ["S01", "S02"],
        "Student_Name": ["Only Name A", "Only Name B"],
    })

    norm = normalize_column_names(df.copy())
    candidates = detect_candidate_subjects(norm)
    print(f"  Detected candidates: {candidates}")

    cleaned, err, warns, summary = validate_and_clean_data(
        df, subject_cols=None, missing_strategy="drop", return_summary=True
    )
    assert cleaned is None, "Should return None when no subject columns"
    assert err is not None, "Should return error message"
    assert "No usable subject" in err, f"Error should mention 'No usable subject', got: {err}"
    print(f"  Error message returned: '{err}'")
    print(f"\n  TEST 5 OVERALL: {PASS}")


# ──────────────────────────────────────────────────────────────
# TEST 6: Out-of-range marks (< 0 or > 100)
# ──────────────────────────────────────────────────────────────
def test_out_of_range_marks():
    separator("TEST 6: Out-of-Range Marks")
    df = pd.DataFrame({
        "Student_ID": ["O01", "O02", "O03", "O04"],
        "Student_Name": ["Valid", "Negative", "Over100", "AlsoValid"],
        "Mathematics": [70, -10, 110, 55],
        "Science": [80, 80, 80, 40],
        "Computer_Science": [90, 90, 90, 65],
    })

    cleaned, err, warns, summary = validate_and_clean_data(
        df, missing_strategy="drop", return_summary=True
    )
    assert err is None, f"Unexpected error: {err}"
    assert len(cleaned) == 2, f"Expected 2 valid rows, got {len(cleaned)}"
    print(f"  Rows after excluding OOB: {len(cleaned)}")

    # Check that Negative and Over100 were excluded
    remaining_names = set(cleaned["name"].tolist())
    assert "Valid" in remaining_names, "Valid should remain"
    assert "AlsoValid" in remaining_names, "AlsoValid should remain"
    assert "Negative" not in remaining_names, "Negative should be excluded"
    assert "Over100" not in remaining_names, "Over100 should be excluded"
    print(f"  Correct rows excluded: {PASS}")

    # Check summary details
    assert summary["out_of_bounds_rows"] == 2, f"Expected 2 OOB rows, got {summary['out_of_bounds_rows']}"
    assert len(summary["out_of_bounds_details"]) == 2
    print(f"  OOB details count: {len(summary['out_of_bounds_details'])}")
    for detail in summary["out_of_bounds_details"]:
        print(f"    - {detail}")
    
    print(f"\n  TEST 6 OVERALL: {PASS}")


# ──────────────────────────────────────────────────────────────
# TEST 6b: Out-of-range NOT imputed even with impute strategy
# ──────────────────────────────────────────────────────────────
def test_out_of_range_not_imputed():
    separator("TEST 6b: OOB Marks NOT Imputed Even with Impute Strategy")
    df = pd.DataFrame({
        "Student_ID": ["O01", "O02", "O03"],
        "Student_Name": ["Valid", "Negative", "Over100"],
        "Mathematics": [70, -10, 110],
        "Science": [80, 80, 80],
        "Computer_Science": [90, 90, 90],
    })

    cleaned, err, warns, summary = validate_and_clean_data(
        df, missing_strategy="impute", return_summary=True
    )
    assert err is None, f"Unexpected error: {err}"
    assert len(cleaned) == 1, f"Expected 1 valid row, got {len(cleaned)}"
    assert cleaned.iloc[0]["name"] == "Valid"
    # No imputation should have happened (no missing values in valid rows)
    assert summary["values_imputed_count"] == 0
    print(f"  OOB rows excluded, not imputed: {PASS}")
    print(f"\n  TEST 6b OVERALL: {PASS}")


# ──────────────────────────────────────────────────────────────
# TEST 7: Imputation fails when subject has NO valid values
# ──────────────────────────────────────────────────────────────
def test_imputation_no_valid_values():
    separator("TEST 7: Imputation with No Valid Values in a Subject")
    df = pd.DataFrame({
        "Student_ID": ["A01", "A02"],
        "Student_Name": ["Student A", "Student B"],
        "Mathematics": [None, None],  # ALL missing
        "Science": [80, 70],
        "Computer_Science": [90, 85],
    })

    cleaned, err, warns, summary = validate_and_clean_data(
        df, missing_strategy="impute", return_summary=True
    )
    assert cleaned is None, "Should return None when a subject has no valid values for imputation"
    assert err is not None, "Should return error message"
    assert "no valid values" in err.lower() or "cannot" in err.lower(), f"Error should mention no valid values, got: {err}"
    print(f"  Error message: '{err}'")
    print(f"\n  TEST 7 OVERALL: {PASS}")


# ──────────────────────────────────────────────────────────────
# TEST 8: Empty dataset
# ──────────────────────────────────────────────────────────────
def test_empty_dataset():
    separator("TEST 8: Empty Dataset")
    df = pd.DataFrame()
    cleaned, err, warns, summary = validate_and_clean_data(
        df, missing_strategy="drop", return_summary=True
    )
    assert cleaned is None
    assert err is not None
    assert "empty" in err.lower()
    print(f"  Error message: '{err}'")
    print(f"\n  TEST 8 OVERALL: {PASS}")


# ──────────────────────────────────────────────────────────────
# TEST 9: Mixed missing + OOB (combined scenario)
# ──────────────────────────────────────────────────────────────
def test_mixed_missing_and_oob():
    separator("TEST 9: Mixed Missing Values + Out-of-Range Marks")
    df = pd.DataFrame({
        "Student_ID": ["M01", "M02", "M03", "M04"],
        "Student_Name": ["Clean", "MissingMath", "NegativeScience", "AllGood"],
        "Mathematics": [80, None, 60, 75],
        "Science": [90, 70, -5, 85],
        "Computer_Science": [85, 65, 80, 90],
    })

    # With DROP strategy
    cleaned, err, warns, summary = validate_and_clean_data(
        df, missing_strategy="drop", return_summary=True
    )
    assert err is None, f"Unexpected error: {err}"
    # M03 excluded (OOB), M02 dropped (missing), M01+M04 remain
    assert len(cleaned) == 2, f"Expected 2 rows, got {len(cleaned)}"
    remaining = set(cleaned["name"].tolist())
    assert "Clean" in remaining
    assert "AllGood" in remaining
    print(f"  DROP strategy - remaining: {remaining}: {PASS}")

    # With IMPUTE strategy
    cleaned2, err2, warns2, summary2 = validate_and_clean_data(
        df, missing_strategy="impute", return_summary=True
    )
    assert err2 is None, f"Unexpected error: {err2}"
    # M03 excluded (OOB first), then M02's missing Math imputed from mean of M01(80), M04(75) = 77.5
    assert len(cleaned2) == 3, f"Expected 3 rows, got {len(cleaned2)}"
    remaining2 = set(cleaned2["name"].tolist())
    assert "NegativeScience" not in remaining2, "NegativeScience should be excluded (OOB)"
    assert "MissingMath" in remaining2, "MissingMath should be kept (imputed)"
    
    bob_row = cleaned2[cleaned2["name"] == "MissingMath"].iloc[0]
    expected_mean = (80 + 75) / 2  # 77.5
    assert abs(bob_row["math_marks"] - expected_mean) < 0.01, f"Expected imputed math={expected_mean}, got {bob_row['math_marks']}"
    print(f"  IMPUTE strategy - MissingMath math imputed to {bob_row['math_marks']}: {PASS}")
    print(f"  OOB excluded before imputation: {PASS}")
    print(f"\n  TEST 9 OVERALL: {PASS}")


# ──────────────────────────────────────────────────────────────
# Run all tests
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    tests = [
        test_different_subject_columns,
        test_no_usable_subject_columns,
        test_out_of_range_marks,
        test_out_of_range_not_imputed,
        test_imputation_no_valid_values,
        test_empty_dataset,
        test_mixed_missing_and_oob,
    ]
    
    passed = 0
    failed = 0
    errors = []
    
    for test_fn in tests:
        try:
            test_fn()
            passed += 1
        except Exception as e:
            failed += 1
            errors.append((test_fn.__name__, str(e)))
            print(f"\n  {FAIL}: {e}")
    
    print(f"\n{'='*60}")
    print(f"  FINAL RESULTS: {passed} passed, {failed} failed out of {len(tests)} tests")
    print(f"{'='*60}")
    
    if errors:
        print("\nFailed tests:")
        for name, err in errors:
            print(f"  - {name}: {err}")
        sys.exit(1)
    else:
        print("\n🎉 All remaining tests passed!")
        sys.exit(0)
