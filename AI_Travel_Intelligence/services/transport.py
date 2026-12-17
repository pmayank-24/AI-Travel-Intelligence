import ast
import re




def parse_location(value):
    """
    Parse one or more transportation records safely.
    First attempt to parse the complete dictionary.
    This preserves semicolons inside quoted text.
    """

    if isinstance(value, dict):
        return value

    if value is None:
        return {}

    text = str(value).strip()

    if not text:
        return {}

    # First: try parsing the complete value.
    try:
        parsed = ast.literal_eval(text)

        if isinstance(parsed, dict):
            return parsed

    except (ValueError, SyntaxError):
        pass

    # Fallback: handle multiple dictionary records.
    # Used when records are separated by semicolons.
    for part in text.split(";"):
        part = part.strip()

        try:
            parsed = ast.literal_eval(part)

            if isinstance(parsed, dict):
                return parsed

        except (ValueError, SyntaxError):
            continue

    return {
        "name": text,
        "distance_km": None
    }



def clean_text(text):
    """
    Clean transportation text and remove unwanted
    reference markers from the dataset.
    """

    if text is None:
        return ""

    text = str(text)

    # Remove reference markers such as [web:256]
    text = re.sub(r"\[web:\d+\]", "", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    # Clean spaces around punctuation
    text = re.sub(r"\s+([.,;])", r"\1", text)

    return text.strip()


def get_transport_information(destination_row):
    """
    Extract transportation information for a destination.
    """

    accessibility = clean_text(
        destination_row.get("Accessibility", "")
    )

    airport = parse_location(
        destination_row.get("Nearest_Airport", "")
    )

    railway = parse_location(
        destination_row.get("Nearest_Railway_Station", "")
    )

    road_connectivity = clean_text(
        destination_row.get("Road_Connectivity", "")
    )

    return {
        "accessibility": accessibility,
        "airport": airport,
        "railway": railway,
        "road_connectivity": road_connectivity
    }


def get_airport_details(destination_row):
    """
    Return nearest airport details.
    """

    airport = parse_location(
        destination_row.get("Nearest_Airport", "")
    )

    return {
        "name": airport.get("name", "Not available"),
        "distance_km": airport.get("distance_km")
    }


def get_railway_details(destination_row):
    """
    Return nearest railway station details.
    """

    railway = parse_location(
        destination_row.get("Nearest_Railway_Station", "")
    )

    return {
        "name": railway.get("name", "Not available"),
        "distance_km": railway.get("distance_km")
    }



def get_transport_summary(destination_row):
    """
    Generate a complete transportation summary.
    """

    transport = get_transport_information(destination_row)

    airport = transport["airport"]
    railway = transport["railway"]

    airport_name = airport.get("name", "Not available")
    railway_name = railway.get("name", "Not available")

    # Improve railway information for destinations without stations.
    if (
        isinstance(railway_name, str)
        and railway_name.strip().lower().startswith("none")
    ):
        railway_details = (
    railway_name.strip()[4:]
    .lstrip(" (;:-")
    .rstrip(" )")
)

        railway_name = (
            f"No railway station - {railway_details}"
            if railway_details
            else "No railway station available"
        )

    # Return the summary for every destination.
    return {
        "accessibility": transport["accessibility"] or "Not specified",
        "airport_name": airport_name or "Not available",
        "airport_distance_km": airport.get("distance_km"),
        "railway_name": railway_name or "Not available",
        "railway_distance_km": railway.get("distance_km"),
        "road_connectivity": transport["road_connectivity"] or "Not specified"
    }


def is_transport_accessible(destination_row, required_level):
    """
    Check whether a destination matches the
    requested accessibility level.
    """

    actual = clean_text(
        destination_row.get("Accessibility", "")
    ).lower()

    required = clean_text(
        required_level
    ).lower()

    return actual == required


if __name__ == "__main__":

    import pandas as pd

    DATASET_PATH = (
        "data/processed/master_tourism_dataset.csv"
    )

    df = pd.read_csv(DATASET_PATH)

    print("\n====================================")
    print("TRANSPORTATION SERVICE TEST")
    print("====================================")

    destination_name = "Goa"

    destination = df[
        df["Destination"] == destination_name
    ]

    if destination.empty:

        print("Destination not found.")

    else:

        row = destination.iloc[0].to_dict()

        summary = get_transport_summary(row)

        print("Destination:", destination_name)

        print(
            "Accessibility:",
            summary["accessibility"]
        )

        print(
            "Nearest Airport:",
            summary["airport_name"]
        )

        print(
            "Airport Distance:",
            summary["airport_distance_km"],
            "km"
        )

        print(
            "Nearest Railway Station:",
            summary["railway_name"]
        )

        print(
            "Railway Distance:",
            summary["railway_distance_km"],
            "km"
        )

        print(
            "Road Connectivity:",
            summary["road_connectivity"]
        )

    print("====================================")