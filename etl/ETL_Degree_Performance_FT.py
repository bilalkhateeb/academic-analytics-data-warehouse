# Build Degree_Performance_FT from bachelor and master enrollment records.

import os
import pandas as pd

# File paths
base_dir = os.path.dirname(os.path.abspath(__file__))
tri_path = os.path.join(base_dir, "iscritti-triennale-informatica-openrefine.xlsx")
mag_path = os.path.join(base_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
univ_path = os.path.join(base_dir, "University_DT.csv")

# Load the cleaned enrollment files and the university reference dimension.
df_tri = pd.read_excel(tri_path, skiprows=[1], dtype=str)
df_mag = pd.read_excel(mag_path, skiprows=[1], dtype=str)
df_univ = pd.read_csv(univ_path)

# Prepare bachelor degree records.
df_tri["DegreeKey"] = df_tri["CODCLA"]
df_tri["University"] = "UNIVERSITA' DEGLI STUDI DI GENOVA"
df_tri["GraduationDateKey"] = df_tri["DATA_LAUREA"].str.replace("-", "")
df_tri["EnrollmentYearKey"] = df_tri["ANAC_INGRESSO"].str.replace("-", "")
df_tri["ExitYearKey"] = df_tri["ANAC_USCITA"].str.replace("-", "")
df_tri["WithdrawalYearKey"] = df_tri["ANAC_RINUNCIA"].str.replace("-", "")
df_tri["GraduationGrade"] = df_tri["VOTO_LAUREA"]
df_tri["BaseGrade"] = df_tri["BASE_LAUREA"]
df_tri["NbMobility"] = df_tri["PERIODI_MOBILITA"]
df_tri["StudentKey"] = df_tri["PROGRESSIVO"]
df_tri["Source"] = "triennale"

# Students already present in the bachelor file should not get a duplicate bachelor record.
processed = set(df_tri["StudentKey"])

# Prepare master degree records.
records = []
for _, row in df_mag.iterrows():
    prog = row["PROGRESSIVO"]

    # Add the master degree record.
    records.append({
        "DegreeKey": row["CODCLA"],
        "University": "UNIVERSITA' DEGLI STUDI DI GENOVA",
        "StudentKey": prog,
        "GraduationDateKey": "" if pd.isna(row["DATA_LAUREA"]) else row["DATA_LAUREA"].replace("-", ""),
        "EnrollmentYearKey": "" if pd.isna(row["ANAC_INGRESSO"]) else row["ANAC_INGRESSO"].replace("-", ""),
        "ExitYearKey": "" if pd.isna(row["ANAC_USCITA"]) else row["ANAC_USCITA"].replace("-", ""),
        "WithdrawalYearKey": "" if pd.isna(row["ANAC_RINUNCIA"]) else row["ANAC_RINUNCIA"].replace("-", ""),
        "GraduationGrade": row["VOTO_LAUREA"],
        "BaseGrade": row["BASE_LAUREA"],
        "NbMobility": row["PERIODI_MOBILITA"],
        "Source": "magistrale"
    })

    # If the bachelor record only appears inside the master file, add it here.
    if prog not in processed:
        records.append({
            "DegreeKey": row["CODCLA_TRIENNALE"],
            "University": row["UNIV_TRIENNALE"],
            "StudentKey": prog,
            "GraduationDateKey": "" if pd.isna(row["DATA_LAUREA_TRIENNALE"]) else row["DATA_LAUREA_TRIENNALE"].replace("-", ""),
            "EnrollmentYearKey": "" if pd.isna(row["ANAC_INGRESSO_TRIENNALE"]) else row["ANAC_INGRESSO_TRIENNALE"].replace("-", ""),
            "ExitYearKey": "",
            "WithdrawalYearKey": "",
            "GraduationGrade": row["VOTO_LAUREA_TRIENNALE"],
            "BaseGrade": "",
            "NbMobility": "",
            "Source": "magistrale-triennale"
        })

df_mag_cleaned = pd.DataFrame(records)

# Combine bachelor and master records.
df_all = pd.concat([df_tri, df_mag_cleaned], ignore_index=True)

# Attach the university key.
df_all = df_all.merge(df_univ, left_on="University", right_on="UniversityName", how="left")
df_all.drop(columns=["University", "UniversityName"], inplace=True)

# Select the final fact table columns.
df_final = df_all[[
    "DegreeKey", "UniversityKey", "StudentKey", "GraduationDateKey", "EnrollmentYearKey",
    "ExitYearKey", "WithdrawalYearKey", "GraduationGrade", "BaseGrade", "NbMobility"
]]

# Save the degree performance fact table.
output_path = os.path.join(base_dir, "Degree_Performance_FT.csv")
df_final.to_csv(output_path, index=False)
print(f" Degree_Performance_FT.csv saved with {len(df_final)} rows to:\n{output_path}")
