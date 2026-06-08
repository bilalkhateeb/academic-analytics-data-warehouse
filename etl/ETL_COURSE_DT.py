# ETL_COURSE_DT

import os
import pandas as pd

# 1. Set directory and file paths
base_dir = os.path.dirname(os.path.abspath(__file__))
piani_file = os.path.join(base_dir, "piani-informatica-openrefine.xlsx")
output_file = os.path.join(base_dir, "Course_DT.csv")

# 2. Load the Excel file (assuming the second row is explanatory)
df_piani = pd.read_excel(piani_file, dtype=str, skiprows=[1])

# 3. Select only the relevant columns:
#    CODICE_INS => CourseCode
#    DECODIFICA_INS => CourseName
df_course = df_piani[["CODICE_INS", "DECODIFICA_INS"]].copy()

# 4. Remove duplicates so each course is unique
df_course.drop_duplicates(inplace=True)

# 5. Rename columns for your dimension design
df_course.rename(columns={
    "CODICE_INS": "CourseCode",
    "DECODIFICA_INS": "CourseName"
}, inplace=True)

# 6. Export to CSV
df_course.to_csv(output_file, index=False)

print(f"Course_DT.csv created with {len(df_course)} unique rows at:\n{output_file}")
