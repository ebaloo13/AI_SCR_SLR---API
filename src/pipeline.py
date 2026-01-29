import pandas as pd
from prefilter import prefilter

def load_and_clean_excel(path):
    df = pd.read_excel(path, header=4)  # Row 5 is index 4
    df.columns = df.columns.str.strip()
    print("Columns after clean:", df.columns.tolist())
    return df

df_caregiver = load_and_clean_excel("data/input/CKD_Caregiver_burden_SLR.xlsx")
df_patient   = load_and_clean_excel("data/input/CKD_Patient_burden_SLR.xlsx")

# Apply the pre-filter to each one
df_keep_caregiver, df_drop_caregiver = prefilter(df_caregiver)
df_keep_patient,   df_drop_patient   = prefilter(df_patient)

# Save the results
df_keep_caregiver.to_excel("data/output/CKD_Caregiver_AI.xlsx", index=False)
df_drop_caregiver.to_excel("data/output/CKD_Caregiver_Dropped.xlsx", index=False)

df_keep_patient.to_excel("data/output/CKD_Patient_AI.xlsx", index=False)
df_drop_patient.to_excel("data/output/CKD_Patient_Dropped.xlsx", index=False)

print("Pre-filter complete. Results saved to data/output/")
