# Academic Analytics Data Warehouse

This repository contains my academic analytics data warehouse project, built with
enrollment and exam data from the Computer Science programs at the University of Genova.

The project combines bachelor (`triennale`), master (`magistrale`), and study-plan exam
records. The data was cleaned, transformed into dimensional tables, loaded into
PostgreSQL, exported for sharing, and visualized in Power BI.

The goal was to make the data easier to analyze: course performance, degree progress,
graduation outcomes, withdrawals, and student background information.

## Project Flow

```text
Raw Excel files -> OpenRefine-cleaned Excel files -> Python ETL -> PostgreSQL warehouse -> CSV export + Power BI
```

OpenRefine was used for the first cleaning step. Python was used to reshape the cleaned
files into dimensions and fact tables. The final warehouse was completed in PostgreSQL using
pgAdmin4.

The final project outputs are:

- PostgreSQL dump: [`sql/students_dw.sql`](sql/students_dw.sql)
- CSV export from PostgreSQL: [`data/warehouse_export/`](data/warehouse_export/)
- Power BI report: [`powerbi/visualization.pbix`](powerbi/visualization.pbix)
- Project report: [`docs/Project_Report.pdf`](docs/Project_Report.pdf)
- Data dictionary: [`docs/Data_Dictionary.xlsx`](docs/Data_Dictionary.xlsx)

## Data Model

The warehouse uses a fact constellation model: two fact tables share the same dimensions.

### Fact Tables

- `Course_Performance_FT`: one row per student exam/course result.
- `Degree_Performance_FT`: one row per student degree record.

### Dimensions

- `Student_DT`: gender, nationality, and high-school reference.
- `Course_DT`: course key and course name.
- `Degree_DT`: degree program name and type.
- `Date_DT`: date key in `YYYYMMDD` format.
- `University_DT`: university name and type.
- `High_School_DT`: high-school type, diploma grade, base grade, and lode flag.
- `Location_DT`: province and country.

### PostgreSQL Schema

```text
Course_Performance_FT(
  CoursePerformanceKey,
  ExamDateKey,
  StudentKey,
  CourseKey,
  DegreeKey,
  CourseGrade,
  GradeDescription,
  CFU
)

Degree_Performance_FT(
  DegreePerformanceKey,
  UniversityKey,
  DegreeKey,
  StudentKey,
  GraduationDateKey,
  EnrollmentYearKey,
  ExitYearKey,
  WithdrawalYearKey,
  GraduationGrade,
  BaseGrade,
  NbMobility,
  Situation
)

Student_DT(StudentKey, HighSchoolKey, Gender, Nationality)
Course_DT(CourseKey, CourseName)
Degree_DT(DegreeKey, DegreeName, DegreeType)
Date_DT(DateKey, Day, Month, Year)
University_DT(UniversityKey, UniversityName, UniversityType)
High_School_DT(HighSchoolKey, HsDiplomaYearKey, LocationKey, HighSchoolType,
               DiplomaGrade, DiplomaBaseGrade, DiplomaLode)
Location_DT(LocationKey, Province, Country)
```

`GraduationDateKey` stores the graduation date when it exists, using the same `YYYYMMDD`
format as `Date_DT`. Some other lifecycle fields, such as `EnrollmentYearKey`, also use a
date key to represent an academic year value.

## Diagrams

| Dimensional Fact Model | Logical Schema |
| --- | --- |
| ![Dimensional fact model](images/dimensional_fact_model.jpg) | ![Logical schema](images/logical_schema.jpg) |

## Repository Structure

```text
academic-analytics-data-warehouse/
|-- data/
|   |-- checks/              # Data-quality and mismatch checks
|   |-- source_raw/          # Original Excel exports
|   |-- source_cleaned/      # OpenRefine-cleaned Excel files
|   `-- warehouse_export/    # CSV exports from PostgreSQL
|-- docs/
|   |-- Data_Dictionary.xlsx
|   `-- Project_Report.pdf
|-- etl/                     # Python scripts used during ETL
|-- images/                  # Model diagrams and cleaning screenshots
|-- powerbi/
|   `-- visualization.pbix
|-- sql/
|   `-- students_dw.sql
|-- requirements.txt
`-- README.md
```

## ETL and Loading Notes

The Python scripts in [`etl/`](etl/) show the main transformations used during the project:
reading the OpenRefine-cleaned Excel files, selecting useful columns, building dimensions
and fact tables, formatting date keys, checking mismatches, and preparing CSV files for
PostgreSQL.

The final warehouse was completed after loading the data into PostgreSQL with pgAdmin4.
For that reason, the final source of truth is the database dump in
[`sql/students_dw.sql`](sql/students_dw.sql), not a one-command rerun of the Python scripts.
The SQL file is an auto-generated PostgreSQL dump, so its comments are intentionally
machine-generated.

More ETL details are in [`etl/ETL_NOTES.md`](etl/ETL_NOTES.md).

## How to Use

### Restore the PostgreSQL Database

```bash
createdb students_dw
psql -d students_dw -f sql/students_dw.sql
```

This recreates the `student_dw_schema` schema with the warehouse tables and data.

### Use the CSV Exports

The final tables are also available as CSV files in
[`data/warehouse_export/`](data/warehouse_export/). These were exported from PostgreSQL and
can be opened in Power BI, Excel, or another analysis tool.

### Open the Dashboard

Open [`powerbi/visualization.pbix`](powerbi/visualization.pbix) in Power BI Desktop.

## Data Cleaning

OpenRefine was used to clean the original Excel files, including invalid or special grade
values, inconsistent text fields, and date formatting. The cleaned files are stored in
[`data/source_cleaned/`](data/source_cleaned/).

Python was then used for the ETL work: checking bachelor/master mismatches, creating
dimensions and facts, joining keys, and removing duplicate records where needed.

The full methodology is described in [`docs/Project_Report.pdf`](docs/Project_Report.pdf).

## Tech Stack

- Python and pandas
- OpenRefine
- PostgreSQL and pgAdmin4
- Power BI
- Excel and CSV files

## Data and Privacy

The dataset contains pseudonymized student records. It does not include names, emails, or
birth dates, but it does include academic and background attributes such as gender,
nationality, diploma province, grades, enrollment dates, and graduation dates.

The data is included here for academic and portfolio purposes and should not be
redistributed without the proper authorization.

## Author

Bilal Khateeb  
University of Genova  
Predictive Analysis project
