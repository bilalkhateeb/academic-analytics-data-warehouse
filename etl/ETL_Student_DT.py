# Build Student_DT from the cleaned enrollment files.

import os
import pandas as pd

# File paths
base_dir = os.path.dirname(os.path.abspath(__file__))

tri_file = os.path.join(base_dir, "iscritti-triennale-informatica-openrefine.xlsx")
mag_file = os.path.join(base_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
hs_file  = os.path.join(base_dir, "High_School_DT.csv")

# Load the cleaned enrollment files.
df_tri = pd.read_excel(tri_file, dtype=str, skiprows=[1])
df_mag = pd.read_excel(mag_file, dtype=str, skiprows=[1])

# Combine bachelor and master students.
df_tri["source"] = "triennale"
df_mag["source"] = "magistrale"
df_all = pd.concat([df_tri, df_mag], ignore_index=True)

# Keep the student fields needed for the dimension and high-school join.
needed = [
    "PROGRESSIVO",
    "GENERE",
    "STATO_DIPLOMA",
    "TIPO_ISTITUTO",
    "MEDIA_DIPLOMA",
    "BASE_DIPLOMA",
    "DIPLOMA_LODE"
]
df_stud = df_all[needed].fillna("")

# Load the high-school dimension.
df_hs = pd.read_csv(hs_file, dtype=str).fillna("")

# Match students to High_School_DT using the diploma fields available in both tables.
join_cols_student = {
    "TIPO_ISTITUTO": "HighSchoolType",
    "MEDIA_DIPLOMA": "DiplomaGrade",
    "BASE_DIPLOMA": "DiplomaBaseGrade"
}

# Rename student columns so they match High_School_DT before joining.
df_stud_ren = df_stud.rename(columns=join_cols_student)

# Join columns used to find the high-school key.
merge_cols = ["HighSchoolType", "DiplomaGrade", "DiplomaBaseGrade"]

# Attach HighSchoolKey to each student.
df_merged = pd.merge(
    df_stud_ren,
    df_hs[merge_cols + ["HighSchoolKey"]],
    on=merge_cols,
    how="left"
)

# Select the final student dimension columns.
df_student = df_merged[[
    "PROGRESSIVO",
    "HighSchoolKey",
    "GENERE",
    "STATO_DIPLOMA"
]].copy()

df_student.rename(columns={
    "PROGRESSIVO": "StudentKey",
    "GENERE": "Gender",
    "STATO_DIPLOMA": "Nationality"
}, inplace=True)

# Keep one row per student.
df_student.drop_duplicates(subset=["StudentKey"], inplace=True)

# Save the student dimension.
out_path = os.path.join(base_dir, "Student_DT.csv")
df_student.to_csv(out_path, index=False)

print(f"Student_DT.csv saved with {len(df_student)} rows, ignoring DIPLOMA_LODE in the join.")
