from services.budget import calculate_trip_budget, check_budget
from services.accommodation import get_accommodation_summary
from services.transport import get_transport_summary
from services.attractions import get_attraction_summary
from services.itinerary import get_itinerary_summary


def create_travel_plan(
    destination_row,
    days,
    travelers=1,
    budget_category="Budget",
    user_budget=None
):
    """
    Combine all travel services into one complete travel plan.
    """

    # -----------------------------
    # 1. BASIC DESTINATION DETAILS
    # -----------------------------

    destination = destination_row.get(
        "Destination",
        "Unknown Destination"
    )

    state = destination_row.get(
        "State",
        "Not available"
    )

    region = destination_row.get(
        "Region",
        "Not available"
    )

    # -----------------------------
    # 2. BUDGET
    # -----------------------------

    budget = calculate_trip_budget(
        destination_row,
        days=days,
        travelers=travelers,
        category=budget_category
    )

    budget_status = check_budget(
        budget["trip_average"],
        user_budget
    )

    # -----------------------------
    # 3. ACCOMMODATION
    # -----------------------------

    accommodation = get_accommodation_summary(
        destination_row
    )

    # -----------------------------
    # 4. TRANSPORTATION
    # -----------------------------

    transport = get_transport_summary(
        destination_row
    )
    
    # -----------------------------
    # 5. ATTRACTIONS & ACTIVITIES
    # -----------------------------

    attractions = get_attraction_summary(
        destination_row
    )

    # -----------------------------
    # 6. ITINERARY
    # -----------------------------

    itinerary = get_itinerary_summary(
        destination_row,
        requested_days=days
    )

    # -----------------------------
    # 7. ADDITIONAL INFORMATION
    # -----------------------------

    plan = {
        "destination": destination,
        "state": state,
        "region": region,

        "trip_details": {
            "days": days,
            "travelers": travelers,
            "budget_category": budget_category
        },

        "budget": budget,

        "budget_status": budget_status,

        "accommodation": accommodation,

        "transport": transport,

        "attractions": attractions,

        "itinerary": itinerary,

        "additional_information": {
            "ideal_days": destination_row.get(
                "Ideal_Days",
                "Not available"
            ),
            "minimum_days": destination_row.get(
                "Minimum_Days",
                "Not available"
            ),
            "maximum_days": destination_row.get(
                "Maximum_Days",
                "Not available"
            ),
            "best_seasons": destination_row.get(
                "Best_Seasons",
                "Not available"
            ),
            "safety_rating": destination_row.get(
                "Safety_Rating",
                "Not available"
            ),
            "safety_notes": destination_row.get(
                "Safety_Notes",
                "Not available"
            ),
            "local_cuisine": destination_row.get(
                "Local_Cuisine_Must_Try",
                "Not available"
            ),
            "local_culture": destination_row.get(
                "Local_Culture",
                "Not available"
            ),
            "special_considerations": destination_row.get(
                "Special_Considerations",
                "Not available"
            )
        }
    }

    return plan


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    import pandas as pd

    DATASET_PATH = "data/processed/master_tourism_dataset.csv"

    df = pd.read_csv(DATASET_PATH)

    print("\n====================================")
    print("FINAL TRAVEL PLAN SERVICE TEST")
    print("====================================")

    destination_name = "Goa"

    destination = df[
        df["Destination"] == destination_name
    ]

    if destination.empty:

        print("Destination not found.")

    else:

        row = destination.iloc[0].to_dict()

        plan = create_travel_plan(
            destination_row=row,
            days=5,
            travelers=2,
            budget_category="Budget",
            user_budget=25000
        )

        # --------------------------------
        # BASIC INFORMATION
        # --------------------------------

        print("\nDestination:")
        print(plan["destination"])

        print("State:")
        print(plan["state"])

        print("Region:")
        print(plan["region"])

        # --------------------------------
        # TRIP DETAILS
        # --------------------------------

        print("\nTrip Details:")
        print("Days:", plan["trip_details"]["days"])
        print("Travelers:", plan["trip_details"]["travelers"])
        print(
            "Budget Category:",
            plan["trip_details"]["budget_category"]
        )

        # --------------------------------
        # BUDGET
        # --------------------------------

        print("\nBudget:")
        print(
            "Daily Cost: ₹{} - ₹{}".format(
                plan["budget"]["daily_min"],
                plan["budget"]["daily_max"]
            )
        )

        print(
            "Trip Cost: ₹{} - ₹{}".format(
                plan["budget"]["trip_min"],
                plan["budget"]["trip_max"]
            )
        )

        print(
            "Average Trip Cost: ₹{}".format(
                plan["budget"]["trip_average"]
            )
        )

        print(
            "Budget Status:",
            plan["budget_status"]["status"]
        )

        # --------------------------------
        # ACCOMMODATION
        # --------------------------------

        print("\nAccommodation:")

        for option in plan["accommodation"]["options"]:

            print(
                "-",
                option["name"],
                "|",
                option["category"]
            )

        # --------------------------------
        # TRANSPORT
        # --------------------------------

        print("\nTransportation:")

        print(
            "Accessibility:",
            plan["transport"]["accessibility"]
        )

        print(
            "Airport:",
            plan["transport"]["airport_name"]
        )

        print(
            "Airport Distance:",
            plan["transport"]["airport_distance_km"],
            "km"
        )

        print(
            "Railway:",
            plan["transport"]["railway_name"]
        )

        print(
            "Railway Distance:",
            plan["transport"]["railway_distance_km"],
            "km"
        )

        print(
            "Road Connectivity:",
            plan["transport"]["road_connectivity"]
        )

        # --------------------------------
        # ATTRACTIONS
        # --------------------------------

        print("\nPrimary Attractions:")

        for attraction in plan["attractions"]["attractions"]:

            print("-", attraction)

        # --------------------------------
        # ACTIVITIES
        # --------------------------------

        print("\nActivities:")

        for activity in plan["attractions"]["activities"]:

            print("-", activity)

        # --------------------------------
        # ITINERARY
        # --------------------------------

        print("\nItinerary:")

        for day in plan["itinerary"]["generated_itinerary"]:

            print(
                "Day {}: {}".format(
                    day["day"],
                    day["activities"]
                )
            )

        # --------------------------------
        # ADDITIONAL INFORMATION
        # --------------------------------

        print("\nAdditional Information:")

        print(
            "Ideal Days:",
            plan["additional_information"]["ideal_days"]
        )

        print(
            "Minimum Days:",
            plan["additional_information"]["minimum_days"]
        )

        print(
            "Maximum Days:",
            plan["additional_information"]["maximum_days"]
        )

        print(
            "Best Seasons:",
            plan["additional_information"]["best_seasons"]
        )

        print(
            "Safety Rating:",
            plan["additional_information"]["safety_rating"]
        )

        print(
            "Local Cuisine:",
            plan["additional_information"]["local_cuisine"]
        )

    print("\n====================================")