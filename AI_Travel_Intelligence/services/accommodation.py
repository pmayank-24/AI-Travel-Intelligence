import re
import os
import pandas as pd


def clean_text(text):
    """
    Clean extra spaces and formatting issues.
    """
    if text is None:
        return ""

    text = str(text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    # Fix spaces around semicolons
    text = re.sub(r"\s*;\s*", "; ", text)

    return text.strip()


def split_accommodation_options(accommodation_text):
    """
    Split Accommodation_Types into individual options.
    """

    accommodation_text = clean_text(accommodation_text)

    if not accommodation_text:
        return []

    options = accommodation_text.split(";")

    cleaned_options = []

    for option in options:
        option = option.strip()

        if option and option not in cleaned_options:
            cleaned_options.append(option)

    return cleaned_options


def classify_accommodation(option):
    """
    Identify the general category of an accommodation option.
    """

    text = option.lower()

    if "day-trip" in text or "day trip" in text:
        return "Day Trip"

    if "houseboat" in text:
        return "Houseboat"

    if "resort" in text:
        return "Resort"

    if "hotel" in text:
        return "Hotel"

    if "homestay" in text:
        return "Homestay"

    if "guesthouse" in text or "guest house" in text:
        return "Guesthouse"

    if "hostel" in text:
        return "Hostel"

    if "camp" in text or "tented" in text:
        return "Camp"

    if "lodge" in text:
        return "Lodge"

    if "haveli" in text:
        return "Heritage/Haveli"

    if "heritage" in text:
        return "Heritage Stay"

    if "ashram" in text:
        return "Ashram"

    if "dharamshala" in text:
        return "Dharamshala"

    if "cottage" in text:
        return "Cottage"

    if "eco" in text:
        return "Eco Stay"

    if "bungalow" in text:
        return "Bungalow"

    if "retreat" in text:
        return "Retreat"

    if "hut" in text or "shack" in text:
        return "Beach/Hut Stay"

    if "farmstay" in text or "farm stay" in text:
        return "Farmstay"

    return "Other"


def get_accommodation_options(destination_row):
    """
    Get all accommodation options for a destination.
    """

    accommodation_text = destination_row.get(
        "Accommodation_Types",
        ""
    )

    options = split_accommodation_options(accommodation_text)

    result = []

    for option in options:
        result.append({
            "name": option,
            "category": classify_accommodation(option)
        })

    return result


def filter_accommodation_by_type(destination_row, accommodation_type):
    """
    Return accommodation options matching a requested type.
    """

    options = get_accommodation_options(destination_row)

    accommodation_type = str(accommodation_type).strip().lower()

    matched = []

    for option in options:

        if option["category"].lower() == accommodation_type:
            matched.append(option)

    return matched



def get_accommodation_summary(destination_row):
    """
    Separate actual accommodation types from special stay guidance.
    """

    all_options = get_accommodation_options(destination_row)

    accommodation_options = []
    guidance = []

    guidance_keywords = [
        "day trip",
        "day-trip",
        "nearby",
        "limited",
        "very limited",
        "no formal stays",
        "boutique stays",
        "festival tent city",
        "package-based",
        "government-run",
        "cafes-with-rooms",
        "stay in "
    ]

    for option in all_options:

        name = option["name"].strip()
        normalized_name = name.lower()

        is_guidance = any(
            keyword in normalized_name
            for keyword in guidance_keywords
        )

        if is_guidance:
            guidance.append({
                "name": name,
                "category": "Accommodation Guidance"
            })
        else:
            accommodation_options.append(option)

    categories = []

    for option in accommodation_options:
        category = option["category"]

        if category not in categories:
            categories.append(category)

    return {
        "total_options": len(accommodation_options),
        "options": accommodation_options,
        "categories": categories,
        "guidance": guidance
    }


def has_accommodation(destination_row):
    """
    Check whether the destination has accommodation information.
    """

    options = get_accommodation_options(destination_row)

    if not options:
        return False

    return True


if __name__ == "__main__":

    import pandas as pd

    DATASET_PATH = "data/processed/master_tourism_dataset.csv"

    df = pd.read_csv(DATASET_PATH)

    print("\n====================================")
    print("ACCOMMODATION SERVICE TEST")
    print("====================================")

    # Test destination
    destination_name = "Goa"

    destination = df[
        df["Destination"] == destination_name
    ]

    if destination.empty:

        print("Destination not found.")

    else:

        row = destination.iloc[0].to_dict()

        summary = get_accommodation_summary(row)

        print("Destination:", destination_name)
        print("Total Options:", summary["total_options"])

        print("\nAccommodation Options:")

        for option in summary["options"]:

            print(
                "-",
                option["name"],
                "| Category:",
                option["category"]
            )

        print("\nCategories:")

        for category in summary["categories"]:

            print("-", category)

    print("====================================")


ACCOMMODATION_CSV = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data",
    "accommodation",
    "chikmagalur_accommodations_osm.csv"
)


def load_property_catalogue():
    """Load named accommodation listings from the OSM CSV."""
    if not os.path.exists(ACCOMMODATION_CSV):
        return []

    df = pd.read_csv(ACCOMMODATION_CSV)
    df = df.fillna("")

    properties = []

    for _, row in df.iterrows():
        properties.append({
            "property_id": str(row.get("Property_ID", "")),
            "name": str(row.get("Property_Name", "")).strip(),
            "destination": str(row.get("Destination", "")).strip(),
            "state": str(row.get("State", "")).strip(),
            "type": str(row.get("Accommodation_Type", "")).strip(),
            "price_min": row.get("Price_Min", ""),
            "price_max": row.get("Price_Max", ""),
            "facilities": str(row.get("Facilities", "")).strip(),
            "suitable_for": str(row.get("Suitable_For", "")).strip(),
            "website": str(row.get("Official_Website", "")).strip(),
            "source": str(row.get("Source", "")).strip(),
            "last_verified": str(row.get("Last_Verified", "")).strip(),
            "latitude": row.get("Latitude", ""),
            "longitude": row.get("Longitude", ""),
        })

    return properties


def search_properties(destination=None, accommodation_type=None):
    """Filter catalogue listings by destination and type."""
    properties = load_property_catalogue()

    if destination:
        properties = [
            p for p in properties
            if destination.lower() in p["destination"].lower()
        ]

    if accommodation_type:
        properties = [
            p for p in properties
            if p["type"].lower() == accommodation_type.strip().lower()
        ]

    return properties