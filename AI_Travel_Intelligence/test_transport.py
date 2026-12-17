import pandas as pd
from services.transport import get_transport_summary

df = pd.read_csv("data/processed/master_tourism_dataset.csv")

for name in ["Spiti Valley", "Lakshadweep"]:
    row = df[
        df["Destination"].str.contains(name, case=False, na=False)
    ].iloc[0].to_dict()

    print("\n", name)
    print(get_transport_summary(row))
