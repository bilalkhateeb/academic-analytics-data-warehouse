# Predictive Analysis — Student Data Warehouse

A dimensional **data warehouse** for student academic analytics, built from University of
Genova Computer Science enrollment and exam records. The project integrates bachelor
(*triennale*) and master (*magistrale*) data into a clean **star schema** with two fact
tables, loads it into PostgreSQL, and exposes it through a Power BI dashboard.

The goal is to support analysis of **degree completion, course performance, and student
retention**, and to lay the groundwork for predictive modelling of academic outcomes.

---

## Overview

Three raw Excel exports (bachelor enrollments, master enrollments, and study plans / exam
records) are cleaned with OpenRefine and Python, reshaped into conformed dimensions and two
fact tables, exported to CSV, and loaded into a PostgreSQL schema (`student_dw_schema`).
A Power BI report sits on top of the warehouse for exploration and visualization.

```
Raw Excel  ──▶  OpenRefine  ──▶  Python ETL (pandas)  ──▶  CSV  ──▶  PostgreSQL  ──▶  Power BI
 (3 files)      (cleaning)       (dimensions + facts)            (star schema)      (dashboard)
```

## Data Model

The warehouse follows a **galaxy / fact-constellation** design: two fact tables sharing a
set of conformed dimensions.

**Fact tables**
- `Course_Performance_FT` — one row per student exam result (grade, credits/CFU, course).
- `Degree_Performance_FT` — one row per student degree record (graduation grade, enrollment
  and graduation dates, mobility, final situation).

**Dimensions**
- `Student_DT` — student attributes (gender, nationality, high-school reference).
- `Course_DT` — course code and name.
- `Degree_DT` — degree program code, name, and type.
- `Date_DT` — calendar date dimension (`YYYYMMDD` → day / month / year).
- `University_DT` — university name and classification (local / foreign).
- `High_School_DT` — high-school type and diploma grades.
- `Location_DT` — province and country.

### Conceptual & logical design

| Dimensional Fact Model | Logical Schema |
| --- | --- |
| ![DFM](images/dimensional_fact_model.jpg) | ![Logical schema](images/logical_schema.jpg) |

### Schema (as loaded in PostgreSQL)

```
Course_Performance_FT(CoursePerformanceKey, ExamDateKey, StudentKey, CourseKey,
                      DegreeKey, CourseGrade, GradeDescription, CFU)

Degree_Performance_FT(DegreePerformanceKey, UniversityKey, DegreeKey, StudentKey,
                      GraduationDateKey, EnrollmentYearKey, ExitYearKey,
                      WithdrawalYearKey, GraduationGrade, BaseGrade, NbMobility, Situation)

Student_DT(StudentKey, HighSchoolKey, Gender, Nationality)
Course_DT(CourseKey, CourseName)
Degree_DT(DegreeKey, DegreeName, DegreeType)
Date_DT(DateKey, Day, Month, Year)
University_DT(UniversityKey, UniversityName, UniversityType)
High_School_DT(HighSchoolKey, HsDiplomaYearKey, LocationKey, HighSchoolType,
               DiplomaGrade, DiplomaBaseGrade, DiplomaLode)
Location_DT(LocationKey, Province, Country)
```

A full field-level data dictionary is in [`docs/Data_Dictionary.xlsx`](docs/Data_Dictionary.xlsx).

## Repository structure

```
predictive-analysis-student-dw/
├── etl/                       # Python ETL scripts (pandas)
├── sql/
│   └── students_dw.sql        # PostgreSQL dump (schema + data) of the warehouse
├── data/
│   ├── source_raw/            # Original raw Excel exports
│   ├── source_cleaned/        # OpenRefine-cleaned Excel (ETL input)
│   ├── warehouse_export/      # Final dimension + fact tables as CSV
│   └── checks/                # Data-quality / mismatch reports
├── docs/
│   ├── Project_Report.pdf     # Full project report
│   └── Data_Dictionary.xlsx   # Field-level data dictionary
├── images/                    # DFM, logical schema, OpenRefine screenshots
├── powerbi/
│   └── visualization.pbix     # Power BI dashboard
├── requirements.txt
└── README.md
```

## ETL pipeline

The scripts live in [`etl/`](etl/). Each reads from its working directory using
`os.path.dirname(__file__)`, so the simplest way to run them is to place the cleaned source
files and the dimension CSVs alongside the scripts (see *Reproducing* below).

Because of inter-table dependencies, run them in this order:

| # | Script | Produces | Notes |
|---|--------|----------|-------|
| 1 | `dataCheckup.py` | `all_mismatches.csv` | Cross-checks bachelor vs. master fields shared per student; reports inconsistencies. |
| 2 | `ETL_Date_DT.py` | `Date_DT.csv` | Collects all date fields across sources into a date dimension. |
| 3 | `ETL_COURSE_DT.py` | `Course_DT.csv` | Distinct courses from the study-plan file. |
| 4 | `ETL_HighSchool_DT.py` | `High_School_DT.csv` | Needs `Date_DT.csv` and `Location_DT.csv`. |
| 5 | `ETL_Student_DT.py` | `Student_DT.csv` | Needs `High_School_DT.csv`. |
| 6 | `ETL_Course_Performance_FT.py` | `Course_Performance_FT.csv` | Joins exams to Date / Student / Course / Degree dims. |
| 7 | `ETL_Degree_Performance_FT.py` | `Degree_Performance_FT.csv` | Needs `University_DT.csv`; merges bachelor + master degree records. |

> `LoadTransform.py` is an earlier version of `ETL_Course_Performance_FT.py` (same logic);
> it is kept for reference.
>
> The `Location_DT`, `University_DT`, and `Degree_DT` dimensions are small curated reference
> tables (provided in `data/warehouse_export/`) rather than script-generated.

## Reproducing the warehouse

### 1. Run the ETL

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Stage inputs next to the scripts, then run in the order above:
cp data/source_cleaned/*.xlsx etl/
cp data/warehouse_export/Location_DT.csv data/warehouse_export/University_DT.csv \
   data/warehouse_export/Degree_DT.csv etl/

cd etl
python ETL_Date_DT.py
python ETL_COURSE_DT.py
python ETL_HighSchool_DT.py
python ETL_Student_DT.py
python ETL_Course_Performance_FT.py
python ETL_Degree_Performance_FT.py
```

### 2. Load into PostgreSQL

The repository already includes a full dump of the loaded warehouse. To restore it:

```bash
createdb students_dw
psql -d students_dw -f sql/students_dw.sql
```

This recreates the `student_dw_schema` schema with all tables and data. The individual CSVs
in `data/warehouse_export/` can also be imported directly via `COPY` or pgAdmin.

### 3. Explore in Power BI

Open [`powerbi/visualization.pbix`](powerbi/visualization.pbix) in Power BI Desktop and point
the data source at your PostgreSQL instance (or the exported CSVs).

## Data cleaning & quality

Raw records required substantial cleaning, performed in **OpenRefine** and Python:

- Removed invalid / special grade formats (e.g. `ritirato`, `0/0`).
- Normalized text fields and unified date formats to `YYYY-MM-DD`.
- Generated surrogate / foreign keys by joining to dimension tables.
- Enforced uniqueness on dimension records and de-duplicated fact rows.
- Reconciled fields that appear in both bachelor and master files per student
  (`dataCheckup.py` → `data/checks/`).

See [`docs/Project_Report.pdf`](docs/Project_Report.pdf) for the full methodology.

## Tech stack

**Python** (pandas) · **OpenRefine** · **PostgreSQL** · **Power BI** · **Excel/CSV**

## Data & privacy

The dataset contains **pseudonymized** student records (identified by a progressive numeric
key, with no names, emails, or birthdates) covering University of Genova Computer Science
students. It includes individual-level attributes such as gender, nationality, province of
diploma, grades, and enrollment/graduation dates. The data is included here for academic and
portfolio purposes. If you are not the original author, do not redistribute the data without
appropriate authorization.

## Author

**Bilal Khateeb** — University of Genova (Università degli Studi di Genova)
Predictive Analysis project.
