#ETL_HighSchool_DT

import os
import pandas as pd

# Paths
base_dir = os.path.dirname(os.path.abspath(__file__))
location_path = os.path.join(base_dir, "Location_DT.csv")
date_path = os.path.join(base_dir, "Date_DT.csv")
mag_path = os.path.join(base_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
tri_path = os.path.join(base_dir, "iscritti-triennale-informatica-openrefine.xlsx")

# Load reference dimensions
location_df = pd.read_csv(location_path)
date_df = pd.read_csv(date_path, dtype={"DateKey": str})

# Load source Excel files
df_mag = pd.read_excel(mag_path, skiprows=[1], dtype=str)
df_tri = pd.read_excel(tri_path, skiprows=[1], dtype=str)

# Add source column and concatenate
df_mag["source"] = "magistrale"
df_tri["source"] = "triennale"
df_all = pd.concat([df_mag, df_tri], ignore_index=True)

# Format date into DateKey string (YYYYMMDD)
df_all["ANNO_DIPLOMA_parsed"] = pd.to_datetime(df_all["ANNO_DIPLOMA"], errors='coerce')
df_all = df_all.dropna(subset=["ANNO_DIPLOMA_parsed"])
df_all["HsDiplomaYearKey"] = df_all["ANNO_DIPLOMA_parsed"].dt.strftime("%Y%m%d")

# Join with Date_DT
df_all = df_all.merge(date_df, left_on="HsDiplomaYearKey", right_on="DateKey", how="inner")

# Join with Location_DT
df_all = df_all.merge(
    location_df,
    left_on=["PROVINCIA_DIPLOMA", "STATO_DIPLOMA"],
    right_on=["Province", "Country"],
    how="inner"
)

# Prepare High_School_DT
final_highschool = df_all[[
    "DateKey",                # HsDiplomaYearKey
    "LocationKey",
    "TIPO_ISTITUTO",         # HighSchoolType
    "MEDIA_DIPLOMA",         # DiplomaGrade
    "BASE_DIPLOMA",          # DiplomaBaseGrade
    "DIPLOMA_LODE"           # DiplomaLode
]].copy()

final_highschool.columns = [
    "HsDiplomaYearKey",
    "LocationKey",
    "HighSchoolType",
    "DiplomaGrade",
    "DiplomaBaseGrade",
    "DiplomaLode"
]

# Convert DiplomaLode to integer boolean (0 or 1)
final_highschool["DiplomaLode"] = final_highschool["DiplomaLode"].fillna(0).astype(int)

# drop duplicates
final_highschool = final_highschool.drop_duplicates()

# Export
output_path = os.path.join(base_dir, "High_School_DT.csv")
final_highschool.to_csv(output_path, index=False)
print(f"High_School_DT.csv saved to {output_path}")
