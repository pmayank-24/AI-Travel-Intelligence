import pandas as pd
from services.budget import calculate_trip_budget

df = pd.read_csv("data/processed/master_tourism_dataset.csv")

categories = ["Budget", "Mid-Range", "Luxury"]
failed = []

print("\nALL DESTINATIONS BUDGET VALIDATION")
print("=" * 55)

for _, row in df.iterrows():
    destination = row["Destination"]

    for category in categories:
        try:
            result = calculate_trip_budget(
                row,
                days=5,
                travelers=2,
                category=category
            )

            minimum = result["trip_min"]
            maximum = result["trip_max"]

            if minimum < 0 or maximum < minimum:
                failed.append((destination, category, "Invalid range"))

        except Exception as error:
            failed.append((destination, category, str(error)))

print("Total destinations:", len(df))
print("Total calculations:", len(df) * len(categories))
print("Failed calculations:", len(failed))

if failed:
    print("\nFAILED CASES:")
    for item in failed:
        print(item)
else:
    print("\nALL BUDGET CALCULATIONS PASSED!")

print("=" * 55)