import os
import pandas as pd

# Mapping dictionary: Magistrale column -> corresponding Triennale column
mag_to_tri = {
    "CODCLA_TRIENNALE": "CODCLA",                
    "DECO_CLA_TRIENNALE": "DECO_CLA",             
    "DATA_LAUREA_TRIENNALE": "DATA_LAUREA",       
    "VOTO_LAUREA_TRIENNALE": "VOTO_LAUREA",        
    "ANAC_INGRESSO_TRIENNALE": "ANAC_INGRESSO",    
    # High school fields (identical in both files)
    "ANNO_DIPLOMA": "ANNO_DIPLOMA",
    "MEDIA_DIPLOMA": "MEDIA_DIPLOMA",
    "BASE_DIPLOMA": "BASE_DIPLOMA",
    "DIPLOMA_LODE": "DIPLOMA_LODE",
    "TIPO_ISTITUTO": "TIPO_ISTITUTO",
    "PROVINCIA_DIPLOMA": "PROVINCIA_DIPLOMA",
    "STATO_DIPLOMA": "STATO_DIPLOMA"
}

# 1) Helper function to compare two values 
def values_match(a, b):
    if pd.isna(a) and pd.isna(b):
        return True
    if pd.isna(a) or pd.isna(b):
        return False
    return str(a).strip().lower() == str(b).strip().lower()

# 2) Load Excel
current_dir = os.path.dirname(os.path.abspath(__file__))
mag_file = os.path.join(current_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
tri_file = os.path.join(current_dir, "iscritti-triennale-informatica-openrefine.xlsx")

# Skip row 2 (explanatory) so row 1 is header
df_mag = pd.read_excel(mag_file, dtype=str, header=0, skiprows=[1])
df_tri = pd.read_excel(tri_file, dtype=str, header=0, skiprows=[1])

# Ensure PROGRESSIVO in both
if "PROGRESSIVO" not in df_mag.columns or "PROGRESSIVO" not in df_tri.columns:
    raise Exception("Column 'PROGRESSIVO' is missing in one of the files!")

# 3) Rename all magistrale columns with a "MAST_" prefix except 'PROGRESSIVO'
mag_rename_all = {}
for col in df_mag.columns:
    if col != "PROGRESSIVO":
        mag_rename_all[col] = "MAST_" + col

df_mag.rename(columns=mag_rename_all, inplace=True)

# 4) For each special column in mag_to_tri, rename 'MAST_<original>' to '<triennale>_mag'
for mag_col, tri_col in mag_to_tri.items():
    mast_col = "MAST_" + mag_col  # e.g., MAST_CODCLA_TRIENNALE
    if mast_col in df_mag.columns:
        df_mag.rename(columns={mast_col: tri_col + "_mag"}, inplace=True)
    else:
        print(f"Warning: Column {mast_col} not found in magistrale (after MAST_ rename). Skipping rename for {mag_col}.")

# 5) Merge on PROGRESSIVO
merged = pd.merge(df_mag, df_tri, on="PROGRESSIVO", how="inner")

# 6) Compare & accumulate mismatches
print("Checking mismatches for dictionary fields...")
fields_to_compare = list(mag_to_tri.values())

all_mismatches = []  # list to collect mismatch records from all fields

for tri_field in fields_to_compare:
    mag_field = tri_field + "_mag"
    if mag_field not in merged.columns or tri_field not in merged.columns:
        print(f"Skipping comparison for {tri_field}: missing {mag_field} or {tri_field}.")
        continue

    # Identify rows where the values differ
    mask = ~merged.apply(lambda row: values_match(row[mag_field], row[tri_field]), axis=1)
    mismatches = merged[mask].copy()

    if mismatches.empty:
        print(f"All values match for field {tri_field}.")
    else:
        print(f"\nMismatches for field {tri_field}:")
        print(mismatches[["PROGRESSIVO", mag_field, tri_field]])

        # Prepare mismatch rows for export
        mismatch_records = mismatches.apply(
            lambda row: {
                "PROGRESSIVO": row["PROGRESSIVO"],
                "Field": tri_field,
                "MagistraleValue": row[mag_field],
                "TriennaleValue": row[tri_field]
            },
            axis=1
        )
        all_mismatches.extend(mismatch_records.tolist())

# 7) Export all mismatches to a CSV, if any
if all_mismatches:
    mismatches_df = pd.DataFrame(all_mismatches)
    export_path = os.path.join(current_dir, "all_mismatches.csv")
    mismatches_df.to_csv(export_path, index=False)
    print(f"\nExported all mismatches to: {export_path}")
else:
    print("\nNo mismatches found across all fields.")

print("\nDone checking for mismatches.")
