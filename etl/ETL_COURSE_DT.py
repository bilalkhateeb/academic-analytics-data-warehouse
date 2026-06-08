# Build Course_DT from the cleaned study-plan file.

import os
import pandas as pd

# File paths
base_dir = os.path.dirname(os.path.abspath(__file__))
piani_file = os.path.join(base_dir, "piani-informatica-openrefine.xlsx")
output_file = os.path.join(base_dir, "Course_DT.csv")

# The second row contains explanatory text, so it is skipped.
df_piani = pd.read_excel(piani_file, dtype=str, skiprows=[1])

# Keep the course identifier and course name.
df_course = df_piani[["CODICE_INS", "DECODIFICA_INS"]].copy()

# Keep one row per course.
df_course.drop_duplicates(inplace=True)

# Rename source columns to warehouse column names.
df_course.rename(columns={
    "CODICE_INS": "CourseKey",
    "DECODIFICA_INS": "CourseName"
}, inplace=True)

# Save the course dimension.
df_course.to_csv(output_file, index=False)

print(f"Course_DT.csv created with {len(df_course)} unique rows at:\n{output_file}")
