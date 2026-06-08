# Course_Performance_FT

import os
import pandas as pd

# === File Paths ===
base_dir = os.path.dirname(os.path.abspath(__file__))  # Current script directory
piani_path = os.path.join(base_dir, "piani-informatica-openrefine.xlsx")
date_path = os.path.join(base_dir, "Date_DT.csv")
student_path = os.path.join(base_dir, "Student_DT.csv")
course_path = os.path.join(base_dir, "Course_DT.csv")
degree_path = os.path.join(base_dir, "Degree_DT.csv")

# === Load Data ===
df = pd.read_excel(piani_path, skiprows=[1], dtype=str)
df_date = pd.read_csv(date_path, dtype={"DateKey": str})
df_student = pd.read_csv(student_path, dtype=str)
df_course = pd.read_csv(course_path, dtype=str)
df_degree = pd.read_csv(degree_path, dtype=str)

# === Clean and Prepare Fact Table Columns ===
df["ExamDateKey"] = df["DATA_ESAME"].str.replace("-", "", regex=False)
df["StudentKey"] = df["PROGRESSIVO"]
df["CourseKey"] = df["CODICE_INS"]
df["DegreeKey"] = df["CODCLA"]
df["CourseGrade"] = df["VOTO"]
df["GradeDescription"] = df["DESCRIZIONE_VOTO"]
df["CFU"] = df["CFU"]

# === Join with Dimensions ===

# Join with Date_DT
before = len(df)
df = df.merge(df_date[["DateKey"]], left_on="ExamDateKey", right_on="DateKey", how="inner")
after = len(df)
print("✅ No rows dropped when joining with Date_DT." if before == after else f"⚠️ {before - after} rows dropped when joining with Date_DT.")

# Join with Student_DT
before = len(df)
df = df.merge(df_student[["StudentKey"]], on="StudentKey", how="inner")
after = len(df)
print("✅ No rows dropped when joining with Student_DT." if before == after else f"⚠️ {before - after} rows dropped when joining with Student_DT.")

# Join with Course_DT
before = len(df)
df = df.merge(df_course[["CourseKey"]], on="CourseKey", how="inner")
after = len(df)
print("✅ No rows dropped when joining with Course_DT." if before == after else f"⚠️ {before - after} rows dropped when joining with Course_DT.")

# Join with Degree_DT
before = len(df)
df = df.merge(df_degree[["DegreeKey"]], on="DegreeKey", how="inner")
after = len(df)
print("✅ No rows dropped when joining with Degree_DT." if before == after else f"⚠️ {before - after} rows dropped when joining with Degree_DT.")

# === Final Output ===
df_final = df[[
    "ExamDateKey", "StudentKey", "CourseKey", "DegreeKey",
    "CourseGrade", "GradeDescription", "CFU"
]]

# Export to CSV
output_path = os.path.join(base_dir, "Course_Performance_FT.csv")
df_final.to_csv(output_path, index=False)
print(f"\n✅ Course_Performance_FT.csv saved with {len(df_final)} rows at:\n{output_path}")
