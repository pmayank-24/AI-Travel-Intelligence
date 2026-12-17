import json
import pandas as pd
from pathlib import Path


# ============================================================
# 1. FILE PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = BASE_DIR / "data" / "tourism_source" / "india_tourism_dataset.json"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "master_tourism_dataset.csv"


# ============================================================
# 2. LOAD JSON DATA
# ============================================================

print("=" * 60)
print("LOADING TOURISM DATA")
print("=" * 60)

with open(SOURCE_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

print(f"Source records loaded: {len(data)}")


# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================

def clean_text(value):
    """
    Convert values into clean strings.
    """
    if value is None:
        return ""

    if isinstance(value, list):
        return "; ".join(str(x).strip() for x in value)

    if isinstance(value, dict):
        return "; ".join(
            f"{key}: {value}"
            for key, value in value.items()
        )

    return str(value).strip()


def merge_values(values):
    """
    Merge multiple values while removing duplicates.
    """
    result = []

    for value in values:

        if value is None:
            continue

        if isinstance(value, list):
            items = value

        else:
            items = [value]

        for item in items:

            item = str(item).strip()

            if item and item not in result:
                result.append(item)

    return "; ".join(result)


def first_non_empty(values):
    """
    Return the first non-empty value.
    """
    for value in values:

        if value is not None:

            value = str(value).strip()

            if value:
                return value

    return ""


# ============================================================
# 4. CREATE DATAFRAME
# ============================================================

df = pd.DataFrame(data)

print(f"Original rows: {len(df)}")
print(f"Original columns: {len(df.columns)}")


# ============================================================
# 5. NORMALIZE DESTINATION NAME
# ============================================================

df["destination_key"] = (
    df["destination_name"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.lower()
)


# ============================================================
# 6. MERGE DUPLICATE DESTINATIONS
# ============================================================

merged_records = []

for destination_key, group in df.groupby("destination_key", sort=False):

    if destination_key == "":
        continue

    record = {}

    # --------------------------------------------------------
    # Basic information
    # --------------------------------------------------------

    record["Destination"] = first_non_empty(
        group["destination_name"].tolist()
    )

    record["State"] = first_non_empty(
        group["state"].tolist()
    )

    record["District"] = merge_values(
        group["district"].tolist()
    )

    record["Region"] = first_non_empty(
        group["region"].tolist()
    )

    # --------------------------------------------------------
    # Geographic / accessibility information
    # --------------------------------------------------------

    record["Coordinates"] = merge_values(
        group["coordinates"].tolist()
    )

    record["Altitude_M"] = first_non_empty(
        group["altitude_m"].tolist()
    )

    record["Accessibility"] = merge_values(
        group["accessibility"].tolist()
    )

    record["Nearest_Airport"] = merge_values(
        group["nearest_airport"].tolist()
    )

    record["Nearest_Railway_Station"] = merge_values(
        group["nearest_railway_station"].tolist()
    )

    record["Nearest_Major_City"] = merge_values(
        group["nearest_major_city"].tolist()
    )

    record["Road_Connectivity"] = merge_values(
        group["road_connectivity"].tolist()
    )

    # --------------------------------------------------------
    # Recommendation-related information
    # --------------------------------------------------------

    record["Popularity_Score"] = pd.to_numeric(
        group["popularity_score"],
        errors="coerce"
    ).max()

    record["Budget_Category"] = merge_values(
        group["budget_category"].tolist()
    )

    record["Mid_Range_Category"] = merge_values(
        group["mid_range_category"].tolist()
    )

    record["Luxury_Category"] = merge_values(
        group["luxury_category"].tolist()
    )

    record["Trip_Types"] = merge_values(
        group["trip_types"].tolist()
    )

    record["Ideal_For"] = merge_values(
        group["ideal_for"].tolist()
    )

    record["Ideal_For_Why"] = merge_values(
        group["ideal_for_why"].tolist()
    )

    # --------------------------------------------------------
    # Attractions / activities
    # --------------------------------------------------------

    record["Primary_Attractions"] = merge_values(
        group["primary_attractions"].tolist()
    )

    record["Activities_Available"] = merge_values(
        group["activities_available"].tolist()
    )

    record["Unique_Experiences"] = merge_values(
        group["unique_experiences"].tolist()
    )

    record["Hidden_Gems"] = merge_values(
        group["hidden_gems"].tolist()
    )

    # --------------------------------------------------------
    # Season information
    # --------------------------------------------------------

    record["Best_Seasons"] = merge_values(
        group["best_seasons"].tolist()
    )

    record["Avoid_Seasons"] = merge_values(
        group["avoid_seasons"].tolist()
    )

    record["Peak_Tourist_Season"] = merge_values(
        group["peak_tourist_season"].tolist()
    )

    record["Off_Season"] = merge_values(
        group["off_season"].tolist()
    )

    # --------------------------------------------------------
    # Weather
    # --------------------------------------------------------

    record["Average_Temperature"] = merge_values(
        group["average_temperature"].tolist()
    )

    record["Rainfall_Pattern"] = merge_values(
        group["rainfall_pattern"].tolist()
    )

    # --------------------------------------------------------
    # Trip duration
    # --------------------------------------------------------

    record["Minimum_Days"] = pd.to_numeric(
        group["minimum_days"],
        errors="coerce"
    ).min()

    record["Ideal_Days"] = pd.to_numeric(
        group["ideal_days"],
        errors="coerce"
    ).max()

    record["Maximum_Days"] = pd.to_numeric(
        group["maximum_days"],
        errors="coerce"
    ).max()

    # --------------------------------------------------------
    # Itinerary
    # --------------------------------------------------------

    record["Suggested_Itinerary"] = merge_values(
        group["suggested_itinerary"].tolist()
    )

    # --------------------------------------------------------
    # Accommodation
    # --------------------------------------------------------

    record["Accommodation_Types"] = merge_values(
        group["accommodation_types"].tolist()
    )

    # --------------------------------------------------------
    # Food
    # --------------------------------------------------------

    record["Food_Scene"] = merge_values(
        group["food_scene"].tolist()
    )

    record["Local_Cuisine_Must_Try"] = merge_values(
        group["local_cuisine_must_try"].tolist()
    )

    # --------------------------------------------------------
    # Safety / connectivity
    # --------------------------------------------------------

    record["Safety_Rating"] = pd.to_numeric(
        group["safety_rating"],
        errors="coerce"
    ).max()

    record["Safety_Notes"] = merge_values(
        group["safety_notes"].tolist()
    )

    record["Internet_Connectivity"] = merge_values(
        group["internet_connectivity"].tolist()
    )

    record["Mobile_Network"] = merge_values(
        group["mobile_network"].tolist()
    )

    record["ATM_Availability"] = merge_values(
        group["atm_availability"].tolist()
    )

    # --------------------------------------------------------
    # Local information
    # --------------------------------------------------------

    record["Language_Spoken"] = merge_values(
        group["language_spoken"].tolist()
    )

    record["Permits_Required"] = merge_values(
        group["permits_required"].tolist()
    )

    record["Permits_Details"] = merge_values(
        group["permits_details"].tolist()
    )

    record["Local_Culture"] = merge_values(
        group["local_culture"].tolist()
    )

    record["Festivals_Events"] = merge_values(
        group["festivals_events"].tolist()
    )

    record["Local_Customs"] = merge_values(
        group["local_customs"].tolist()
    )

    record["Shopping_Highlights"] = merge_values(
        group["shopping_highlights"].tolist()
    )

    # --------------------------------------------------------
    # Additional information
    # --------------------------------------------------------

    record["Special_Considerations"] = merge_values(
        group["special_considerations"].tolist()
    )

    record["Recent_Developments"] = merge_values(
        group["recent_developments"].tolist()
    )

    record["Sustainability_Notes"] = merge_values(
        group["sustainability_notes"].tolist()
    )

    record["User_Reviews_Summary"] = merge_values(
        group["user_reviews_summary"].tolist()
    )

    record["Data_Sources"] = merge_values(
        group["data_sources"].tolist()
    )

    record["Last_Updated"] = merge_values(
        group["last_updated"].tolist()
    )

    merged_records.append(record)


# ============================================================
# 7. CREATE MASTER DATAFRAME
# ============================================================

master_df = pd.DataFrame(merged_records)


# ============================================================
# 8. SAVE MASTER DATASET
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

master_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ============================================================
# 9. DISPLAY RESULTS
# ============================================================

print()
print("=" * 60)
print("MASTER DATASET CREATED")
print("=" * 60)

print(f"Original records       : {len(df)}")
print(f"Unique destinations    : {len(master_df)}")
print(f"Final columns          : {len(master_df.columns)}")

print()
print("Output file:")
print(OUTPUT_FILE)

print()
print("First 5 destinations:")

print(
    master_df[
        [
            "Destination",
            "State",
            "Region",
            "Popularity_Score",
            "Trip_Types"
        ]
    ].head().to_string(index=False)
)

print()
print("=" * 60)
print("DONE")
print("=" * 60)