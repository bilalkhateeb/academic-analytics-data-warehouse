#Degree_Performance_FT

import os
import pandas as pd

# Set file paths (assuming files are in same directory as this script)
base_dir = os.path.dirname(os.path.abspath(__file__))
tri_path = os.path.join(base_dir, "iscritti-triennale-informatica-openrefine.xlsx")
mag_path = os.path.join(base_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
univ_path = os.path.join(base_dir, "University_DT.csv")

# Load files
df_tri = pd.read_excel(tri_path, skiprows=[1], dtype=str)
df_mag = pd.read_excel(mag_path, skiprows=[1], dtype=str)
df_univ = pd.read_csv(univ_path)

# --- Process Triennale ---
df_tri["DegreeKey"] = df_tri["CODCLA"]
df_tri["University"] = "UNIVERSITA' DEGLI STUDI DI GENOVA"
df_tri["GraduationYearKey"] = df_tri["DATA_LAUREA"].str.replace("-", "")
df_tri["EnrollmentYearKey"] = df_tri["ANAC_INGRESSO"].str.replace("-", "")
df_tri["ExitYearKey"] = df_tri["ANAC_USCITA"].str.replace("-", "")
df_tri["WithdrawalYearKey"] = df_tri["ANAC_RINUNCIA"].str.replace("-", "")
df_tri["GraduationGrade"] = df_tri["VOTO_LAUREA"]
df_tri["BaseGrade"] = df_tri["BASE_LAUREA"]
df_tri["NbMobility"] = df_tri["PERIODI_MOBILITA"]
df_tri["StudentKey"] = df_tri["PROGRESSIVO"]
df_tri["Source"] = "triennale"

# Track already processed students
processed = set(df_tri["StudentKey"])

# --- Process Magistrale ---
records = []
for _, row in df_mag.iterrows():
    prog = row["PROGRESSIVO"]

    # Add magistrale record
    records.append({
        "DegreeKey": row["CODCLA"],
        "University": "UNIVERSITA' DEGLI STUDI DI GENOVA",
        "StudentKey": prog,
        "GraduationYearKey": str(row["DATA_LAUREA"]).replace("-", ""),
        "EnrollmentYearKey": str(row["ANAC_INGRESSO"]).replace("-", ""),
        "ExitYearKey": str(row["ANAC_USCITA"]).replace("-", ""),
        "WithdrawalYearKey": str(row["ANAC_RINUNCIA"]).replace("-", ""),
        "GraduationGrade": row["VOTO_LAUREA"],
        "BaseGrade": row["BASE_LAUREA"],
        "NbMobility": row["PERIODI_MOBILITA"],
        "Source": "magistrale"
    })

    # Add triennale record if not already processed
    if prog not in processed:
        records.append({
            "DegreeKey": row["CODCLA_TRIENNALE"],
            "University": row["UNIV_TRIENNALE"],
            "StudentKey": prog,
            "GraduationYearKey": str(row["DATA_LAUREA_TRIENNALE"]).replace("-", ""),
            "EnrollmentYearKey": str(row["ANAC_INGRESSO_TRIENNALE"]).replace("-", ""),
            "ExitYearKey": "",
            "WithdrawalYearKey": "",
            "GraduationGrade": row["VOTO_LAUREA_TRIENNALE"],
            "BaseGrade": "",
            "NbMobility": "",
            "Source": "magistrale-triennale"
        })

df_mag_cleaned = pd.DataFrame(records)

# --- Combine all records ---
df_all = pd.concat([df_tri, df_mag_cleaned], ignore_index=True)

# --- Join with University_DT ---
df_all = df_all.merge(df_univ, left_on="University", right_on="UniversityName", how="left")
df_all.drop(columns=["University", "UniversityName"], inplace=True)

# --- Final format ---
df_final = df_all[[
    "DegreeKey", "UniversityKey", "StudentKey", "GraduationYearKey", "EnrollmentYearKey",
    "ExitYearKey", "WithdrawalYearKey", "GraduationGrade", "BaseGrade", "NbMobility"
]]

# --- Export ---
output_path = os.path.join(base_dir, "Degree_Performance_FT.csv")
df_final.to_csv(output_path, index=False)
print(f" Degree_Performance_FT.csv saved with {len(df_final)} rows to:\n{output_path}")
