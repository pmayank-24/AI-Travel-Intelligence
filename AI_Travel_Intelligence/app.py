from pathlib import Path

from flask import Flask, render_template, request
from services.accommodation import search_properties
import pandas as pd

from models.expanded_recommender import recommend_destinations

from services.budget import (
    calculate_trip_budget,
    check_budget
)

from services.travel_plan import (
    create_travel_plan
)


app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "data" / "processed" / "master_tourism_dataset.csv"


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ============================================================
# RECOMMENDATION PAGE
# ============================================================

@app.route("/recommend", methods=["POST"])
def recommend():

    # --------------------------------------------------------
    # Get user inputs
    # --------------------------------------------------------

    trip_type = request.form.get(
        "trip_type"
    )

    region = request.form.get(
        "region"
    )

    season = request.form.get(
        "season"
    )

    accessibility = request.form.get(
        "accessibility"
    )

    ideal_for = request.form.get(
        "ideal_for"
    )

    activity = request.form.get(
        "activity"
    )

    starting_location = request.form.get(
        "starting_location",
        ""
    )

    accommodation_preference = request.form.get(
        "accommodation_preference",
        ""
    )

    transport_preference = request.form.get(
        "transport_preference",
        ""
    )

    budget_category = request.form.get(
        "budget_category",
        "Budget"
    )

    days = request.form.get(
        "days",
        5
    )

    travelers = request.form.get(
        "travelers",
        1
    )

    user_budget = request.form.get(
        "budget",
        ""
    )


    # --------------------------------------------------------
    # Convert days
    # --------------------------------------------------------

    try:

        days = int(
            float(days)
        )

    except (TypeError, ValueError):
        days = 5

    days = min(max(days, 1), 30)


    # --------------------------------------------------------
    # Convert travelers
    # --------------------------------------------------------

    try:

        travelers = int(
            travelers
        )

    except (TypeError, ValueError):
        travelers = 1

    travelers = min(max(travelers, 1), 20)


    # --------------------------------------------------------
    # Convert budget
    # --------------------------------------------------------

    try:

        user_budget = float(
            user_budget
        )

        if user_budget <= 0:

            user_budget = None

    except (TypeError, ValueError):
        user_budget = None


    # --------------------------------------------------------
    # Generate recommendations
    # --------------------------------------------------------

    recommendations = recommend_destinations(

        trip_type=trip_type,

        region=region,

        season=season,

        accessibility=accessibility,

        ideal_for=ideal_for,

        activity=activity,

        days=days,

        top_n=5
    )


    # --------------------------------------------------------
    # Add budget information
    # --------------------------------------------------------

    recommendation_list = []


    for _, row in recommendations.iterrows():

        destination_data = row.to_dict()


        budget = calculate_trip_budget(

            destination_data,

            days=days,

            travelers=travelers,

            category=budget_category
        )


        budget_status = check_budget(

            budget["trip_average"],

            user_budget
        )


        destination_data["Budget_Info"] = budget

        destination_data["Budget_Status"] = budget_status


        recommendation_list.append(
            destination_data
        )


    # --------------------------------------------------------
    # Display recommendations
    # --------------------------------------------------------

    return render_template(

        "recommendations.html",

        recommendations=recommendation_list,

        trip_type=trip_type,

        region=region,

        season=season,

        accessibility=accessibility,

        ideal_for=ideal_for,

        activity=activity,

        starting_location=starting_location,

        accommodation_preference=accommodation_preference,

        transport_preference=transport_preference,

        budget_category=budget_category,

        budget=user_budget,

        days=days,

        travelers=travelers
    )


# ============================================================
# FULL TRAVEL PLAN
# ============================================================

@app.route("/travel-plan", methods=["POST"])
def travel_plan():

    # --------------------------------------------------------
    # Selected destination
    # --------------------------------------------------------

    destination_name = request.form.get(
        "destination"
    )


    # --------------------------------------------------------
    # Trip duration
    # --------------------------------------------------------

    try:

        days = int(
            float(
                request.form.get(
                    "days",
                    5
                )
            )
        )

    except (TypeError, ValueError):
        days = 5

    days = min(max(days, 1), 30)


    # --------------------------------------------------------
    # Number of travelers
    # --------------------------------------------------------

    try:

        travelers = int(
            request.form.get(
                "travelers",
                1
            )
        )

    except (TypeError, ValueError):
        travelers = 1

    travelers = min(max(travelers, 1), 20)


    # --------------------------------------------------------
    # Budget category
    # --------------------------------------------------------

    budget_category = request.form.get(
        "budget_category",
        "Budget"
    )


    # --------------------------------------------------------
    # User budget
    # --------------------------------------------------------

    try:

        user_budget = float(
            request.form.get(
                "budget",
                0
            )
        )

        if user_budget <= 0:

            user_budget = None

    except:

        user_budget = None


    # --------------------------------------------------------
    # Load master dataset
    # --------------------------------------------------------

    df = pd.read_csv(DATASET_PATH)


    # --------------------------------------------------------
    # Find selected destination
    # --------------------------------------------------------

    destination = df[
        df["Destination"] == destination_name
    ]


    # --------------------------------------------------------
    # Destination not found
    # --------------------------------------------------------

    if destination.empty:

        return (
            "Destination not found.",
            404
        )


    # --------------------------------------------------------
    # Convert destination row
    # --------------------------------------------------------

    destination_row = (
        destination.iloc[0].to_dict()
    )
    print("\n===== TRANSPORT DEBUG =====")
    print("Selected destination:", destination_row.get("Destination"))
    print("Airport raw:", destination_row.get("Nearest_Airport"))
    print("Railway raw:", destination_row.get("Nearest_Railway_Station"))
    print("===========================\n")

    # --------------------------------------------------------
    # Create complete travel plan
    # --------------------------------------------------------

    plan = create_travel_plan(

        destination_row=destination_row,

        days=days,

        travelers=travelers,

        budget_category=budget_category,

        user_budget=user_budget
    )


# --------------------------------------------------------
# Display complete plan
# --------------------------------------------------------

    # Load named accommodation listings for the selected destination.
    # The catalogue currently contains named OSM listings for Chikmagalur only;
    # other destinations still show accommodation types from the master dataset.
    accommodation_properties = search_properties(
        destination=destination_name
    )[:5] if destination_name else []

    # Display complete plan
    return render_template(
        "travel_plan.html",
        plan=plan,
        accommodation_properties=accommodation_properties
    )

# ============================================================
# RUN FLASK APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )