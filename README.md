# Student Performance Analyzer

An Exploratory Data Analysis (EDA) Dashboard for Student Academic Performance. Built with **Python**, **Streamlit**, **Pandas**, and **Plotly**.

---

## 📌 Features & Architecture

### 1. Default Dataset (`student_performance.csv`)
- **25 fictional students** across diverse academic performance bands (high achievers, average performers, borderline passing students, and students needing academic intervention).
- Standardized columns: `Student_ID`, `Student_Name`, `Mathematics`, `Science`, `Computer_Science`.
- Strictly fictional data with scores ranging from 0 to 100.

### 2. Four Dashboard Sections
1. **📊 1. Overview**:
   - Executive branding with Title & Subtitle.
   - Top KPI cards: Total Students, Class Average Marks, Highest Marks (with top student average), and Lowest Marks (with lowest student average).
   - Strict Pass/Fail summary metrics (threshold $\ge 35$ in all 3 subjects).
   - Qualification ratio donut chart and class-wide average score distribution.
   - Automated data mining insights (Class Topper, Subject Strengths, Areas for Improvement, Distinction Achievers, Academic Intervention list).

2. **📚 2. Subject Performance**:
   - Subject average score cards (Mathematics, Science, Computer Science).
   - Grouped bar chart comparing Subject Averages, Maximums, and Minimums.
   - Interactive subject selector filter: Drill down into individual subjects to view highest/lowest scorers, pass rates, and subject score distribution.

3. **👨‍🎓 3. Student Analysis**:
   - Interactive filter by academic result (All Students, Passed Only, Failed Only).
   - Sorting options (Highest Average, Lowest Average, Name A-Z, Student ID).
   - Color-coded student average bar chart with cutoff threshold line.
   - Student Report Card Lookup: Select any student to view their individual marks, status in each subject, and aggregate score.

4. **📋 4. Dataset Explorer**:
   - Search by student name or ID (safe regex-free searching).
   - Filter by Pass/Fail status.
   - One-click CSV export of analyzed results.
   - Expandable descriptive summary statistics (`count`, `mean`, `std`, `min`, `median`, `max`).

---

## 📂 Project Structure

```text
student performance analyser/
├── app.py                      # Main Streamlit dashboard application
├── student_performance.csv     # 25-student default dataset
├── sample_students.csv         # Legacy fallback sample dataset
├── requirements.txt            # Dependencies (streamlit, pandas, plotly)
├── test_app.py                 # Unit test suite
├── comprehensive_test.py       # Verification test suite
└── README.md                   # Documentation and execution guide
```

---

## 🚀 Setup & Execution on macOS

### 1. Open Terminal in the project directory
```bash
cd "/Users/tanishkagawale/student performance analyser"
```

### 2. Activate the virtual environment
```bash
source .venv/bin/activate
```

### 3. Run the Streamlit application
```bash
streamlit run app.py
```

Open **`http://localhost:8501`** in your browser.

---

## 📤 Uploading a Custom CSV File

1. Expand the **🎓 Control Panel** in the left sidebar.
2. Under **Upload Student Marks CSV**, drag and drop your `.csv` file.
3. Supported columns (case-insensitive with flexible naming):
   - `Student_ID` (or `Roll_No`, `ID`)
   - `Student_Name` (or `Name`, `Full_Name`)
   - `Mathematics` (or `Math`, `Maths`)
   - `Science` (or `Sciences`, `Sci`)
   - `Computer_Science` (or `CS`, `Computer`, `Comp_Sci`)
4. You can also click **📄 Download Sample CSV Template** in the sidebar to download a ready-to-use template.
