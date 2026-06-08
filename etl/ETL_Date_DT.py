# Build Date_DT from every date field used in the cleaned source files.

import os
import pandas as pd

# File paths
base_dir = os.path.dirname(os.path.abspath(__file__))

triennale_file = os.path.join(base_dir, "iscritti-triennale-informatica-openrefine.xlsx")
magistrale_file = os.path.join(base_dir, "iscritti-magistrale-informatica-openrefine.xlsx")
piani_file      = os.path.join(base_dir, "piani-informatica-openrefine.xlsx")

# The second row contains explanatory text, so it is skipped.
df_tri = pd.read_excel(triennale_file,  skiprows=[1], dtype=str)
df_mag = pd.read_excel(magistrale_file, skiprows=[1], dtype=str)
df_piani = pd.read_excel(piani_file,    skiprows=[1], dtype=str)

# Date-like columns found in each source file.
date_cols_tri = [
    "ANAC_INGRESSO", "ANAC_USCITA", "ANAC_LAUREA",
    "DATA_LAUREA", "ANAC_RINUNCIA", "ANNO_DIPLOMA"
]
date_cols_mag = [
    "ANAC_INGRESSO", "ANAC_USCITA", "ANAC_LAUREA",
    "DATA_LAUREA", "ANAC_RINUNCIA", "DATA_LAUREA_TRIENNALE",
    "ANAC_INGRESSO_TRIENNALE", "ANNO_DIPLOMA"
]
date_cols_piani = [
    "DATA_ESAME"
]

# Keep only columns that are present in the current files.
cols_tri = [c for c in date_cols_tri  if c in df_tri.columns]
cols_mag = [c for c in date_cols_mag if c in df_mag.columns]
cols_pia = [c for c in date_cols_piani if c in df_piani.columns]

# Combine all date values into one series.
all_dates = pd.concat([
    df_tri[cols_tri].stack(),
    df_mag[cols_mag].stack(),
    df_piani[cols_pia].stack()
], ignore_index=True)

# Invalid dates become NaT and are removed in the next step.
all_dates = pd.to_datetime(all_dates, errors='coerce')

# Keep one row per valid date.
all_dates = all_dates.dropna().drop_duplicates().sort_values()

print(f"Total unique valid dates found: {len(all_dates)}")

# Build the date dimension.
df_date = pd.DataFrame({
    "DateKey": all_dates.dt.strftime("%Y%m%d"),
    "Day":     all_dates.dt.day.astype(str),
    "Month":   all_dates.dt.month.astype(str),
    "Year":    all_dates.dt.year.astype(str)
})

# Save the date dimension.
out_path = os.path.join(base_dir, "Date_DT.csv")
df_date.to_csv(out_path, index=False)
print(f"Date_DT.csv created with {len(df_date)} rows at {out_path}")
