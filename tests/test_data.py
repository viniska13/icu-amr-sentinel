import pandas as pd

df = pd.read_csv("data/icu_lab_results.csv")
print("Rows:", len(df))
print("Columns:", list(df.columns))
print("ICU units:", df["icu_unit"].unique())
print("Organisms:", df["organism"].unique())