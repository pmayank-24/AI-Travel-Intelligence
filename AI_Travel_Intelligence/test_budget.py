
import pandas as pd

from services.budget import (
    parse_budget_data,
    get_budget_category,
    get_destination_budget,
    calculate_daily_cost,
    calculate_trip_budget,
    check_budget,
)


def show_test(name, passed, details=""):
    status = "PASSED" if passed else "FAILED"
    print(f"{status}: {name}")
    if details:
        print(f"  {details}")


def main():
    print("\n" + "=" * 60)
    print("BUDGET SERVICE VALIDATION")
    print("=" * 60)

    # --------------------------------------------------
    # TEST 1: Budget category normalization
    # --------------------------------------------------
    show_test(
        "Budget category normalization",
        get_budget_category("low") == "Budget"
        and get_budget_category("mid range") == "Mid-Range"
        and get_budget_category("premium") == "Luxury",
    )

    # --------------------------------------------------
    # TEST 2: Parse a budget dictionary
    # --------------------------------------------------
    sample = {
        "accommodation_range": [800, 1500],
        "food_range": [300, 600],
        "activities_range": [200, 500],
        "local_transport_range": [100, 200],
        "total_daily_range": [1400, 2800],
    }

    parsed = parse_budget_data(str(sample))

    show_test(
        "Budget dictionary parsing",
        parsed == sample,
    )

    # --------------------------------------------------
    # TEST 3: Daily cost calculation
    # --------------------------------------------------
    destination = {
        "Budget_Category": sample,
        "Mid_Range_Category": {
            "total_daily_range": [3300, 6600]
        },
        "Luxury_Category": {
            "total_daily_range": [10800, 26100]
        },
    }

    daily = calculate_daily_cost(destination, "Budget")

    show_test(
        "Daily cost calculation",
        daily["daily_min"] == 1400
        and daily["daily_max"] == 2800
        and daily["daily_average"] == 2100,
        str(daily),
    )

    # --------------------------------------------------
    # TEST 4: Trip total calculation
    # --------------------------------------------------
    trip = calculate_trip_budget(
        destination,
        days=5,
        travelers=2,
        category="Budget",
    )

    show_test(
        "Five-day budget for two travellers",
        trip["trip_min"] == 14000
        and trip["trip_max"] == 28000
        and trip["trip_average"] == 21000,
        str({
            "minimum": trip["trip_min"],
            "maximum": trip["trip_max"],
            "average": trip["trip_average"],
        }),
    )

    # --------------------------------------------------
    # TEST 5: Mid-range and luxury calculations
    # --------------------------------------------------
    mid = calculate_trip_budget(
        destination, 5, 2, "Mid-Range"
    )

    luxury = calculate_trip_budget(
        destination, 5, 2, "Luxury"
    )

    show_test(
        "Mid-range and luxury categories",
        mid["trip_min"] == 33000
        and mid["trip_max"] == 66000
        and luxury["trip_min"] == 108000
        and luxury["trip_max"] == 261000,
    )

    # --------------------------------------------------
    # TEST 6: Budget status
    # --------------------------------------------------
    within = check_budget(20000, 25000)
    over = check_budget(30000, 25000)
    missing = check_budget(20000, None)
    invalid = check_budget(20000, "invalid")

    show_test(
        "Budget status checks",
        within["within_budget"] is True
        and within["difference"] == 5000
        and over["within_budget"] is False
        and over["difference"] == 5000
        and missing["within_budget"] is None
        and invalid["status"] == "Invalid Budget",
    )

    # --------------------------------------------------
    # TEST 7: Invalid trip inputs
    # --------------------------------------------------
    invalid_trip = calculate_trip_budget(
        destination,
        days=0,
        travelers=-2,
        category="Budget",
    )

    show_test(
        "Invalid days and travellers use minimum of one",
        invalid_trip["days"] == 1
        and invalid_trip["travelers"] == 1,
    )

    # --------------------------------------------------
    # TEST 8: Actual dataset budget records
    # --------------------------------------------------
    data_path = "data/processed/master_tourism_dataset.csv"
    df = pd.read_csv(data_path)

    print("\nACTUAL DATASET CHECK")
    print("Destinations:", len(df))

    required = [
        "Destination",
        "Budget_Category",
        "Mid_Range_Category",
        "Luxury_Category",
    ]

    missing_columns = [
        column for column in required
        if column not in df.columns
    ]

    if missing_columns:
        show_test(
            "Dataset budget columns",
            False,
            str(missing_columns),
        )
    else:
        show_test("Dataset budget columns", True)

        actual_row = df.iloc[0]

        print("\nSample destination:", actual_row["Destination"])

        for category in ["Budget", "Mid-Range", "Luxury"]:
            result = calculate_trip_budget(
                actual_row,
                days=5,
                travelers=2,
                category=category,
            )

            print(
                f"{category}: "
                f"₹{result['trip_min']:,.0f} - "
                f"₹{result['trip_max']:,.0f}"
            )

            show_test(
                f"{category} actual dataset calculation",
                result["trip_min"] >= 0
                and result["trip_max"] >= result["trip_min"],
            )

    print("\n" + "=" * 60)
    print("BUDGET TESTING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
