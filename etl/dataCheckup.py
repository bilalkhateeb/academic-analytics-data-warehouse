import os
import pandas as pd

# Columns from the master file that should match the bachelor file
mag_to_tri = {
    "CODCLA_TRIENNALE": "CODCLA",                
    "DECO_CLA_TRIENNALE": "DECO_CLA",             
    "DATA_LAUREA_TRIENNALE": "DATA_LAUREA",       
    "VOTO_LAUREA_TRIENNALE": "VOTO_LAUREA",        
    "ANAC_INGRESSO_TRIENNALE": "ANAC_INGRESSO",    
    # High-school fields shared by both files
    "ANNO_DIPLOMA": "ANNO_DIPLOMA",
    "MEDIA_DIPLOMA": "MEDIA_DIPLOMA",
    "BASE_DIPLOMA": "BASE_DIPLOMA",
    "DIPLOMA_LODE": "DIPLOMA_LODE",
    "TIPO_ISTITUTO": "TIPO_ISTITUTO",
    "PROVINCIA_DIPLOMA": "PROVINCIA_DIPLOMA",
    "STATO_DIPLOMA": "STATO_DIPLOMA"
}

# Compare two values after trimming spaces and ignoring case.
def values_match(a, b):
    if pd.isna(a) and pd.isna(b):
        return True
    if pd.isna(a) or pd.isna(b):
        return False
    return str(a).strip().lower() == str(b).strip().lower()

# Load the cleaned enrollment files.
current_dir = os.path.dirname(os.path.abspath(__file__))
mag_file = os.path.join(current_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
tri_file = os.path.join(current_dir, "iscritti-triennale-informatica-openrefine.xlsx")

# The second row contains explanatory text, so it is skipped.
df_mag = pd.read_excel(mag_file, dtype=str, header=0, skiprows=[1])
df_tri = pd.read_excel(tri_file, dtype=str, header=0, skiprows=[1])

# PROGRESSIVO is the student identifier used to compare the two files.
if "PROGRESSIVO" not in df_mag.columns or "PROGRESSIVO" not in df_tri.columns:
    raise Exception("Column 'PROGRESSIVO' is missing in one of the files!")

# Prefix master columns so they do not conflict with bachelor columns after the merge.
mag_rename_all = {}
for col in df_mag.columns:
    if col != "PROGRESSIVO":
        mag_rename_all[col] = "MAST_" + col

df_mag.rename(columns=mag_rename_all, inplace=True)

# Rename the mapped master columns to make the comparison easier.
for mag_col, tri_col in mag_to_tri.items():
    mast_col = "MAST_" + mag_col
    if mast_col in df_mag.columns:
        df_mag.rename(columns={mast_col: tri_col + "_mag"}, inplace=True)
    else:
        print(f"Warning: Column {mast_col} not found in magistrale (after MAST_ rename). Skipping rename for {mag_col}.")

# Compare only students that appear in both files.
merged = pd.merge(df_mag, df_tri, on="PROGRESSIVO", how="inner")

# Check each mapped field and collect the mismatches.
print("Checking mismatches for dictionary fields...")
fields_to_compare = list(mag_to_tri.values())

all_mismatches = []

for tri_field in fields_to_compare:
    mag_field = tri_field + "_mag"
    if mag_field not in merged.columns or tri_field not in merged.columns:
        print(f"Skipping comparison for {tri_field}: missing {mag_field} or {tri_field}.")
        continue

    # Rows where the master value and bachelor value are different.
    mask = ~merged.apply(lambda row: values_match(row[mag_field], row[tri_field]), axis=1)
    mismatches = merged[mask].copy()

    if mismatches.empty:
        print(f"All values match for field {tri_field}.")
    else:
        print(f"\nMismatches for field {tri_field}:")
        print(mismatches[["PROGRESSIVO", mag_field, tri_field]])

        # Store the mismatch in a simple report format.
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

# Export the mismatch report if any differences were found.
if all_mismatches:
    mismatches_df = pd.DataFrame(all_mismatches)
    export_path = os.path.join(current_dir, "all_mismatches.csv")
    mismatches_df.to_csv(export_path, index=False)
    print(f"\nExported all mismatches to: {export_path}")
else:
    print("\nNo mismatches found across all fields.")

print("\nDone checking for mismatches.")
