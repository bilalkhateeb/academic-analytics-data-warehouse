#ETLStudent_DT

import os
import pandas as pd

# Setup
base_dir = os.path.dirname(os.path.abspath(__file__))

# Paths
tri_file = os.path.join(base_dir, "iscritti-triennale-informatica-openrefine.xlsx")
mag_file = os.path.join(base_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
hs_file  = os.path.join(base_dir, "High_School_DT.csv")  # Contains HighSchoolKey
# The user wants: StudentKey => PROGRESSIVO, HighSchoolKey => from HS table, Gender => GENERE, Nationality => STATO_DIPLOMA

# Load the Excel
df_tri = pd.read_excel(tri_file, dtype=str, skiprows=[1])
df_mag = pd.read_excel(mag_file, dtype=str, skiprows=[1])

# Merge them
df_tri["source"] = "triennale"
df_mag["source"] = "magistrale"
df_all = pd.concat([df_tri, df_mag], ignore_index=True)

# Clean up columns
needed = [
    "PROGRESSIVO",
    "GENERE",
    "STATO_DIPLOMA",
    "TIPO_ISTITUTO",      # for HighSchoolKey join
    "MEDIA_DIPLOMA",
    "BASE_DIPLOMA",
    # DIPLOMA_LODE is present but NOT used for the join
    "DIPLOMA_LODE"
]
df_stud = df_all[needed].fillna("")

# Load High_School_DT
df_hs = pd.read_csv(hs_file, dtype=str).fillna("")

# Our High_School_DT presumably has:
#  HsDiplomaYearKey, LocationKey, HighSchoolType, DiplomaGrade, DiplomaBaseGrade, DiplomaLode, HighSchoolKey

# We'll match only on [HighSchoolType, DiplomaGrade, DiplomaBaseGrade]
# ignoring DiplomaLode for the join
join_cols_student = {
    "TIPO_ISTITUTO": "HighSchoolType",
    "MEDIA_DIPLOMA": "DiplomaGrade",
    "BASE_DIPLOMA": "DiplomaBaseGrade"
}

# Rename the columns in df_stud to match those in High_School_DT
df_stud_ren = df_stud.rename(columns=join_cols_student)

# We'll do the join on these 3 fields
merge_cols = ["HighSchoolType", "DiplomaGrade", "DiplomaBaseGrade"]

# Merge
df_merged = pd.merge(
    df_stud_ren,
    df_hs[merge_cols + ["HighSchoolKey"]],  # only keep the needed columns from HS
    on=merge_cols,
    how="left"  # left means we keep the student row even if no match in HS
)

# Now build the final Student_DT
df_student = df_merged[[
    "PROGRESSIVO",       # => StudentKey
    "HighSchoolKey",
    "GENERE",            # => Gender
    "STATO_DIPLOMA"      # => Nationality
]].copy()

df_student.rename(columns={
    "PROGRESSIVO": "StudentKey",
    "GENERE": "Gender",
    "STATO_DIPLOMA": "Nationality"
}, inplace=True)

# If you only want unique StudentKey rows
df_student.drop_duplicates(subset=["StudentKey"], inplace=True)

# Export
out_path = os.path.join(base_dir, "Student_DT.csv")
df_student.to_csv(out_path, index=False)

print(f"Student_DT.csv saved with {len(df_student)} rows, ignoring DIPLOMA_LODE in the join.")