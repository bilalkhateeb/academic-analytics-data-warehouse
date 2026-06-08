# Build High_School_DT from the cleaned enrollment files.

import os
import pandas as pd

# File paths
base_dir = os.path.dirname(os.path.abspath(__file__))
location_path = os.path.join(base_dir, "Location_DT.csv")
date_path = os.path.join(base_dir, "Date_DT.csv")
mag_path = os.path.join(base_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
tri_path = os.path.join(base_dir, "iscritti-triennale-informatica-openrefine.xlsx")

# Load the reference dimensions needed for the joins.
location_df = pd.read_csv(location_path)
date_df = pd.read_csv(date_path, dtype={"DateKey": str})

# Load the cleaned enrollment files.
df_mag = pd.read_excel(mag_path, skiprows=[1], dtype=str)
df_tri = pd.read_excel(tri_path, skiprows=[1], dtype=str)

# Combine bachelor and master rows.
df_mag["source"] = "magistrale"
df_tri["source"] = "triennale"
df_all = pd.concat([df_mag, df_tri], ignore_index=True)

# Convert diploma year/date to the Date_DT key format.
df_all["ANNO_DIPLOMA_parsed"] = pd.to_datetime(df_all["ANNO_DIPLOMA"], errors='coerce')
df_all = df_all.dropna(subset=["ANNO_DIPLOMA_parsed"])
df_all["HsDiplomaYearKey"] = df_all["ANNO_DIPLOMA_parsed"].dt.strftime("%Y%m%d")

# Keep only rows with a matching diploma date.
df_all = df_all.merge(date_df, left_on="HsDiplomaYearKey", right_on="DateKey", how="inner")

# Attach the location key using province and country.
df_all = df_all.merge(
    location_df,
    left_on=["PROVINCIA_DIPLOMA", "STATO_DIPLOMA"],
    right_on=["Province", "Country"],
    how="inner"
)

# Select and rename the high-school dimension fields.
final_highschool = df_all[[
    "DateKey",
    "LocationKey",
    "TIPO_ISTITUTO",
    "MEDIA_DIPLOMA",
    "BASE_DIPLOMA",
    "DIPLOMA_LODE"
]].copy()

final_highschool.columns = [
    "HsDiplomaYearKey",
    "LocationKey",
    "HighSchoolType",
    "DiplomaGrade",
    "DiplomaBaseGrade",
    "DiplomaLode"
]

# Store DiplomaLode as 0/1.
final_highschool["DiplomaLode"] = final_highschool["DiplomaLode"].fillna(0).astype(int)

# Keep one row per high-school attribute combination.
final_highschool = final_highschool.drop_duplicates().reset_index(drop=True)
final_highschool.insert(0, "HighSchoolKey", range(1, len(final_highschool) + 1))

# Save the high-school dimension.
output_path = os.path.join(base_dir, "High_School_DT.csv")
final_highschool.to_csv(output_path, index=False)
print(f"High_School_DT.csv saved to {output_path}")
