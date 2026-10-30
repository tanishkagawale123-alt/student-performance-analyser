"""
Unit tests for Student Performance Analyzer
Verifying all requirements:
1. Sample dataset loading (25 students from student_performance.csv)
2. Strict Pass/Fail rule (>= 35 in every subject)
3. Column normalization with diverse headers
4. Safe handling of invalid marks (< 0, > 100)
5. Safe handling of missing marks (dropped, not silently modified)
6. Missing required columns error handling
"""

import unittest
import pandas as pd
from app import (
    get_sample_dataframe,
    validate_and_clean_data,
    compute_performance_metrics,
    normalize_column_names,
)


class TestStudentPerformanceAnalyzer(unittest.TestCase):
    def test_sample_dataset_loading(self):
        """Verify default sample dataset contains 25 students and required columns."""
        df = get_sample_dataframe()
        self.assertEqual(len(df), 25)
        cleaned, err, warns = validate_and_clean_data(df)
        self.assertIsNone(err)
        self.assertEqual(len(cleaned), 25)
        expected_cols = {"student_id", "name", "math_marks", "science_marks", "computer_science_marks"}
        self.assertTrue(expected_cols.issubset(set(cleaned.columns)))

    def test_pass_fail_rule(self):
        """A student with an average > 35 but one subject < 35 must FAIL overall."""
        data = pd.DataFrame([{
            "student_id": "TEST01",
            "name": "Borderline Student",
            "math_marks": 34,  # Failed Math (< 35)
            "science_marks": 80,
            "computer_science_marks": 80,
        }])
        cleaned, err, _ = validate_and_clean_data(data)
        self.assertIsNone(err)
        processed = compute_performance_metrics(cleaned, threshold=35)
        self.assertEqual(processed.iloc[0]["result"], "Fail")
        self.assertFalse(processed.iloc[0]["all_subjects_passed"])
        self.assertEqual(processed.iloc[0]["failed_subjects_count"], 1)

    def test_overall_pass_when_all_above_threshold(self):
        """A student with all marks >= 35 passes overall."""
        data = pd.DataFrame([{
            "student_id": "TEST02",
            "name": "Passing Student",
            "math_marks": 35,
            "science_marks": 35,
            "computer_science_marks": 35,
        }])
        cleaned, err, _ = validate_and_clean_data(data)
        self.assertIsNone(err)
        processed = compute_performance_metrics(cleaned, threshold=35)
        self.assertEqual(processed.iloc[0]["result"], "Pass")
        self.assertTrue(processed.iloc[0]["all_subjects_passed"])

    def test_column_normalization_and_aliases(self):
        """Accepts diverse column headers (Student_ID, Mathematics, etc.)."""
        data = pd.DataFrame([{
            "Student_ID": "STU101",
            "Student_Name": "Fictional Student",
            "Mathematics": 75,
            "Science": 80,
            "Computer_Science": 85,
        }])
        cleaned, err, _ = validate_and_clean_data(data)
        self.assertIsNone(err)
        self.assertIn("student_id", cleaned.columns)
        self.assertIn("name", cleaned.columns)
        self.assertIn("math_marks", cleaned.columns)
        self.assertIn("science_marks", cleaned.columns)
        self.assertIn("computer_science_marks", cleaned.columns)

    def test_different_valid_csv(self):
        """Verify another valid custom dataset can be processed accurately."""
        data = pd.DataFrame([
            {"student_id": "C01", "name": "Custom Student A", "math_marks": 90, "science_marks": 92, "computer_science_marks": 94},
            {"student_id": "C02", "name": "Custom Student B", "math_marks": 40, "science_marks": 45, "computer_science_marks": 50},
        ])
        cleaned, err, _ = validate_and_clean_data(data)
        self.assertIsNone(err)
        self.assertEqual(len(cleaned), 2)
        processed = compute_performance_metrics(cleaned, threshold=35)
        self.assertEqual(processed.iloc[0]["result"], "Pass")
        self.assertEqual(processed.iloc[1]["result"], "Pass")

    def test_missing_marks_handling(self):
        """Missing marks are safely dropped (not silently imputed/assumed)."""
        data = pd.DataFrame([
            {"student_id": "M01", "name": "Valid Student", "math_marks": 60, "science_marks": 70, "computer_science_marks": 80},
            {"student_id": "M02", "name": "Missing Science", "math_marks": 60, "science_marks": None, "computer_science_marks": 80},
            {"student_id": "M03", "name": "String Mark", "math_marks": "N/A", "science_marks": 70, "computer_science_marks": 80},
        ])
        cleaned, err, warnings = validate_and_clean_data(data)
        self.assertIsNone(err)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.iloc[0]["name"], "Valid Student")
        self.assertTrue(any("missing" in w.lower() for w in warnings))

    def test_invalid_marks_out_of_bounds(self):
        """Marks below 0 or above 100 are dropped with clear warnings."""
        data = pd.DataFrame([
            {"student_id": "I01", "name": "Valid Student", "math_marks": 70, "science_marks": 70, "computer_science_marks": 70},
            {"student_id": "I02", "name": "Negative Mark", "math_marks": -15, "science_marks": 70, "computer_science_marks": 70},
            {"student_id": "I03", "name": "Over 100 Mark", "math_marks": 125, "science_marks": 70, "computer_science_marks": 70},
        ])
        cleaned, err, warnings = validate_and_clean_data(data)
        self.assertIsNone(err)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.iloc[0]["name"], "Valid Student")
        self.assertTrue(any("outside the 0–100 range" in w for w in warnings))

    def test_missing_required_columns(self):
        """Missing identifier columns produces a descriptive error without crashing."""
        # Dataset missing Student_ID and Name entirely
        data = pd.DataFrame([
            {"math_marks": 70, "science_marks": 80, "computer_science_marks": 90}
        ])
        cleaned, err, warnings = validate_and_clean_data(data)
        self.assertIsNone(cleaned)
        self.assertIsNotNone(err)
        self.assertIn("Missing required identifier", err)

    def test_flexible_subjects_single_column(self):
        """A CSV with only one subject column should still work (flexible subjects)."""
        data = pd.DataFrame([
            {"student_id": "C01", "name": "Single Subject", "math_marks": 70}
        ])
        cleaned, err, warnings = validate_and_clean_data(data)
        self.assertIsNone(err)
        self.assertEqual(len(cleaned), 1)
        # Should use math_marks as the only subject
        processed = compute_performance_metrics(cleaned, threshold=35)
        self.assertEqual(processed.iloc[0]["result"], "Pass")

    def test_no_subject_columns_error(self):
        """A CSV with only identifier columns and no numeric subjects should error."""
        data = pd.DataFrame([
            {"student_id": "C01", "name": "No Subjects"}
        ])
        cleaned, err, warnings = validate_and_clean_data(data)
        self.assertIsNone(cleaned)
        self.assertIsNotNone(err)
        self.assertIn("No usable subject", err)

    def test_mean_imputation(self):
        """Mean imputation fills missing marks with the subject mean."""
        data = pd.DataFrame([
            {"student_id": "I01", "name": "Alice", "math_marks": 80, "science_marks": 90, "computer_science_marks": 70},
            {"student_id": "I02", "name": "Bob", "math_marks": None, "science_marks": 70, "computer_science_marks": 60},
            {"student_id": "I03", "name": "Charlie", "math_marks": 60, "science_marks": 80, "computer_science_marks": 90},
        ])
        cleaned, err, warnings, summary = validate_and_clean_data(
            data, missing_strategy="impute", return_summary=True
        )
        self.assertIsNone(err)
        self.assertEqual(len(cleaned), 3)  # No rows dropped
        self.assertEqual(summary["values_imputed_count"], 1)
        bob = cleaned[cleaned["name"] == "Bob"].iloc[0]
        # Mean of Alice(80) + Charlie(60) = 70
        self.assertAlmostEqual(bob["math_marks"], 70.0, places=1)


if __name__ == "__main__":
    unittest.main()
