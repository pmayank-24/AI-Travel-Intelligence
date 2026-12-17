import pandas as pd

from services.accommodation import (
    get_accommodation_summary,
    search_properties
)

df = pd.read_csv("data/processed/master_tourism_dataset.csv")

print("\n" + "=" * 60)
print("ACCOMMODATION SERVICE VALIDATION")
print("=" * 60)

# TEST 1: Accommodation coverage
missing = 0
available = 0

for _, row in df.iterrows():
    summary = get_accommodation_summary(row)

    if summary["total_options"] == 0:
        missing += 1
    else:
        available += 1

print("\nTEST 1: Dataset Coverage")
print("Total destinations:", len(df))
print("With accommodation information:", available)
print("Without accommodation information:", missing)

# TEST 2: Accommodation categories
all_categories = set()

for _, row in df.iterrows():
    summary = get_accommodation_summary(row)

    for category in summary["categories"]:
        all_categories.add(category)

print("\nTEST 2: Accommodation Categories")
for category in sorted(all_categories):
    print("-", category)

# TEST 3: Named property catalogue
properties = search_properties()

print("\nTEST 3: Named Property Catalogue")
print("Total named properties:", len(properties))

property_destinations = sorted(set(
    p["destination"] for p in properties if p["destination"]
))

print("Destinations with named properties:")
for destination in property_destinations:
    print("-", destination)

# TEST 4: Chikmagalur search
chikmagalur = search_properties(destination="Chikmagalur")

print("\nTEST 4: Chikmagalur Property Search")
print("Properties found:", len(chikmagalur))

for property in chikmagalur[:5]:
    print(
        property["name"],
        "| Type:", property["type"],
        "| Price:", property["price_min"], "-", property["price_max"]
    )

print("\n" + "=" * 60)
print("ACCOMMODATION TESTING COMPLETED")
print("=" * 60)