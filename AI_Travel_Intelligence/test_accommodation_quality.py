import pandas as pd
from services.accommodation import (
    get_accommodation_summary,
    load_property_catalogue
)

df = pd.read_csv("data/processed/master_tourism_dataset.csv")

print("\nACCOMMODATION DATA QUALITY REPORT")
print("=" * 60)

# 1. Category counts
category_counts = {}

for _, row in df.iterrows():
    summary = get_accommodation_summary(row)

    for option in summary["options"]:
        category = option["category"]
        category_counts[category] = category_counts.get(category, 0) + 1

print("\n1. CATEGORY FREQUENCY")

for category, count in sorted(category_counts.items()):
    print(f"{category}: {count}")

# 2. Destinations with Day Trip or Other
print("\n2. DESTINATIONS WITH DAY TRIP / OTHER")

for _, row in df.iterrows():
    summary = get_accommodation_summary(row)

    unusual = [
        option["name"]
        for option in summary["options"]
        if option["category"] in ["Day Trip", "Other"]
    ]

    if unusual:
        print(row["Destination"], ":", unusual)

# 3. Named property data quality
properties = load_property_catalogue()

print("\n3. NAMED PROPERTY DATA QUALITY")
print("Total properties:", len(properties))

missing_names = sum(not p["name"] for p in properties)
missing_prices = sum(
    not str(p["price_min"]).strip()
    or not str(p["price_max"]).strip()
    for p in properties
)

missing_websites = sum(not p["website"] for p in properties)
missing_dates = sum(not p["last_verified"] for p in properties)

print("Missing names:", missing_names)
print("Missing prices:", missing_prices)
print("Missing websites:", missing_websites)
print("Missing verification dates:", missing_dates)

print("\n4. PROPERTY EXAMPLES")

for p in properties[:10]:
    print(
        p["name"],
        "| Type:", p["type"],
        "| Min:", p["price_min"],
        "| Max:", p["price_max"],
        "| Verified:", p["last_verified"]
    )

print("\n" + "=" * 60)
print("QUALITY REPORT COMPLETED")
print("=" * 60)