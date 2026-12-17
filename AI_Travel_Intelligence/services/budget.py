import ast


# ============================================================
# CONVERT DATASET STRING INTO DICTIONARY
# ============================================================

def parse_budget_data(value):
    """Parse one or more budget dictionaries from a dataset cell.

    A small number of rows contain two valid dictionaries separated by a
    semicolon. In that case, combine each numeric range conservatively by
    taking the lowest lower-bound and highest upper-bound. This preserves
    both source estimates instead of silently discarding one.
    """
    if isinstance(value, dict):
        return value

    if value is None:
        return {}

    try:
        parsed = ast.literal_eval(str(value))
        if isinstance(parsed, dict):
            return parsed
        if isinstance(parsed, (list, tuple)) and parsed and all(
            isinstance(item, dict) for item in parsed
        ):
            dictionaries = list(parsed)
        else:
            return {}
    except (ValueError, SyntaxError):
        dictionaries = []
        for part in str(value).split(";"):
            part = part.strip()
            if not part:
                continue
            try:
                item = ast.literal_eval(part)
            except (ValueError, SyntaxError):
                continue
            if isinstance(item, dict):
                dictionaries.append(item)

    if not dictionaries:
        return {}
    if len(dictionaries) == 1:
        return dictionaries[0]

    combined = dict(dictionaries[0])
    for key, first_value in list(combined.items()):
        values = [item.get(key) for item in dictionaries if key in item]
        if key.endswith("_range") and values and all(
            isinstance(item, (list, tuple)) and len(item) >= 2
            for item in values
        ):
            try:
                combined[key] = [
                    min(float(item[0]) for item in values),
                    max(float(item[1]) for item in values),
                ]
            except (TypeError, ValueError):
                combined[key] = first_value
    return combined


def _safe_range(budget, key):
    """Return a validated two-value numeric range for a budget component."""
    value = budget.get(key, [0, 0])
    if not isinstance(value, (list, tuple)) or len(value) < 2:
        return [0.0, 0.0]
    try:
        low, high = float(value[0]), float(value[1])
    except (TypeError, ValueError):
        return [0.0, 0.0]
    return [min(low, high), max(low, high)]


# ============================================================
# NORMALIZE BUDGET CATEGORY
# ============================================================

def get_budget_category(category):

    category = str(category).strip().lower()

    if category in ["budget", "low"]:
        return "Budget"

    if category in ["mid-range", "mid range", "midrange"]:
        return "Mid-Range"

    if category in ["luxury", "premium"]:
        return "Luxury"

    return "Budget"


# ============================================================
# GET DESTINATION BUDGET
# ============================================================

def get_destination_budget(destination_row, category="Budget"):

    category = get_budget_category(category)

    if category == "Budget":

        field = destination_row.get(
            "Budget_Category",
            {}
        )

    elif category == "Mid-Range":

        field = destination_row.get(
            "Mid_Range_Category",
            {}
        )

    else:

        field = destination_row.get(
            "Luxury_Category",
            {}
        )

    return parse_budget_data(field)


# ============================================================
# DAILY COST
# ============================================================

def calculate_daily_cost(
    destination_row,
    category="Budget"
):

    budget = get_destination_budget(
        destination_row,
        category
    )

    total_range = _safe_range(budget, "total_daily_range")

    if not total_range:

        return {
            "daily_min": 0,
            "daily_max": 0,
            "daily_average": 0
        }

    daily_min = float(total_range[0])

    daily_max = float(total_range[1])

    daily_average = (
        daily_min + daily_max
    ) / 2

    return {

        "daily_min": daily_min,

        "daily_max": daily_max,

        "daily_average": daily_average
    }


# ============================================================
# COMPLETE TRIP BUDGET
# ============================================================

def calculate_trip_budget(
    destination_row,
    days,
    travelers=1,
    category="Budget"
):

    try:
        days = max(
            1,
            int(days)
        )
    except:
        days = 1

    try:
        travelers = max(
            1,
            int(travelers)
        )
    except:
        travelers = 1

    budget = get_destination_budget(
        destination_row,
        category
    )

    accommodation = _safe_range(budget, "accommodation_range")

    food = _safe_range(budget, "food_range")

    activities = _safe_range(budget, "activities_range")

    local_transport = _safe_range(budget, "local_transport_range")

    total_daily = _safe_range(budget, "total_daily_range")

    daily_min = float(
        total_daily[0]
    )

    daily_max = float(
        total_daily[1]
    )

    daily_average = (
        daily_min + daily_max
    ) / 2

    trip_min = (
        daily_min
        * days
        * travelers
    )

    trip_max = (
        daily_max
        * days
        * travelers
    )

    trip_average = (
        daily_average
        * days
        * travelers
    )

    return {

        "category": get_budget_category(
            category
        ),

        "days": days,

        "travelers": travelers,

        "accommodation_min": accommodation[0],

        "accommodation_max": accommodation[1],

        "food_min": food[0],

        "food_max": food[1],

        "activities_min": activities[0],

        "activities_max": activities[1],

        "local_transport_min": local_transport[0],

        "local_transport_max": local_transport[1],

        "daily_min": daily_min,

        "daily_max": daily_max,

        "daily_average": daily_average,

        "trip_min": trip_min,

        "trip_max": trip_max,

        "trip_average": trip_average
    }


# ============================================================
# CHECK USER BUDGET
# ============================================================

def check_budget(
    estimated_trip_cost,
    user_budget
):

    if user_budget is None:

        return {

            "status": "Not Provided",

            "difference": 0,

            "within_budget": None

        }

    try:

        user_budget = float(
            user_budget
        )

    except:

        return {

            "status": "Invalid Budget",

            "difference": 0,

            "within_budget": None

        }

    difference = (
        user_budget
        - estimated_trip_cost
    )

    if difference >= 0:

        return {

            "status": "Within Budget",

            "difference": difference,

            "within_budget": True

        }

    return {

        "status": "Over Budget",

        "difference": abs(difference),

        "within_budget": False
        
    }
    # ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    test_destination = {

        "Budget_Category": {
            "accommodation_range": [800, 1500],
            "food_range": [300, 600],
            "activities_range": [200, 500],
            "local_transport_range": [100, 200],
            "total_daily_range": [1400, 2800]
        },

        "Mid_Range_Category": {
            "accommodation_range": [2000, 4000],
            "food_range": [600, 1200],
            "activities_range": [500, 1000],
            "local_transport_range": [200, 400],
            "total_daily_range": [3300, 6600]
        },

        "Luxury_Category": {
            "accommodation_range": [8000, 20000],
            "food_range": [1500, 3000],
            "activities_range": [1000, 2500],
            "local_transport_range": [300, 600],
            "total_daily_range": [10800, 26100]
        }
    }


    result = calculate_trip_budget(

        test_destination,

        days=5,

        travelers=2,

        category="Budget"
    )


    print("\n====================================")

    print("BUDGET SERVICE TEST")

    print("====================================")

    print("Category:",
          result["category"])

    print("Days:",
          result["days"])

    print("Travelers:",
          result["travelers"])

    print(
        "Daily Cost: ₹{} - ₹{}".format(
            result["daily_min"],
            result["daily_max"]
        )
    )

    print(
        "Total Trip Cost: ₹{} - ₹{}".format(
            result["trip_min"],
            result["trip_max"]
        )
    )

    print(
        "Average Trip Cost: ₹{}"
        .format(
            result["trip_average"]
        )
    )

    print("====================================")