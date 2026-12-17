import re


def clean_text(text):
    """
    Clean spacing and formatting problems.
    """

    if text is None:
        return ""

    text = str(text)

    # Add a space after semicolons where missing
    text = re.sub(r";\s*", "; ", text)

    # Remove repeated spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def split_items(text):
    """
    Split a semicolon-separated field into individual items.
    """

    text = clean_text(text)

    if not text:
        return []

    items = text.split(";")

    cleaned_items = []

    for item in items:

        item = item.strip()

        if item and item not in cleaned_items:
            cleaned_items.append(item)

    return cleaned_items


def get_attractions(destination_row):
    """
    Return the primary attractions of a destination.
    """

    attractions = destination_row.get(
        "Primary_Attractions",
        ""
    )

    return split_items(attractions)


def get_activities(destination_row):
    """
    Return activities available at a destination.
    """

    activities = destination_row.get(
        "Activities_Available",
        ""
    )

    return split_items(activities)


def get_attraction_summary(destination_row):
    """
    Return attractions and activities together.
    """

    attractions = get_attractions(destination_row)
    activities = get_activities(destination_row)

    return {
        "attractions": attractions,
        "activities": activities,
        "attraction_count": len(attractions),
        "activity_count": len(activities)
    }


def search_attractions(destination_row, keyword):
    """
    Search attractions using a keyword.
    """

    attractions = get_attractions(destination_row)

    keyword = str(keyword).strip().lower()

    if not keyword:
        return []

    return [
        attraction
        for attraction in attractions
        if keyword in attraction.lower()
    ]


def search_activities(destination_row, keyword):
    """
    Search activities using a keyword.
    """

    activities = get_activities(destination_row)

    keyword = str(keyword).strip().lower()

    if not keyword:
        return []

    return [
        activity
        for activity in activities
        if keyword in activity.lower()
    ]


if __name__ == "__main__":

    import pandas as pd

    DATASET_PATH = (
        "data/processed/master_tourism_dataset.csv"
    )

    df = pd.read_csv(DATASET_PATH)

    print("\n====================================")
    print("ATTRACTIONS SERVICE TEST")
    print("====================================")

    destination_name = "Goa"

    destination = df[
        df["Destination"] == destination_name
    ]

    if destination.empty:

        print("Destination not found.")

    else:

        row = destination.iloc[0].to_dict()

        summary = get_attraction_summary(row)

        print("Destination:", destination_name)

        print("\nPrimary Attractions:")

        for attraction in summary["attractions"]:
            print("-", attraction)

        print("\nActivities:")

        for activity in summary["activities"]:
            print("-", activity)

        print("\nTotal Attractions:",
              summary["attraction_count"])

        print("Total Activities:",
              summary["activity_count"])

    print("====================================")