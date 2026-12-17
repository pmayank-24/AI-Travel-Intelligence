
from models.expanded_recommender import (
    df,
    recommend_destinations,
)

import pandas as pd


def run_test(test_name, preferences):
    print("\n" + "=" * 65)
    print(f"TEST: {test_name}")
    print("=" * 65)

    try:
        results = recommend_destinations(
            **preferences,
            top_n=5,
        )

        if results.empty:
            print("\nRESULT: No recommendations found.")
            return False

        print("\nRECOMMENDATIONS:")
        print(
            results[
                [
                    "Destination",
                    "Region",
                    "Similarity_Score",
                    "Preference_Match",
                    "Duration_Score",
                    "Final_Score",
                ]
            ].to_string(index=False)
        )

        # Check score ranges.
        score_columns = [
            "Similarity_Score",
            "Preference_Match",
            "Duration_Score",
            "Final_Score",
        ]

        scores_valid = results[score_columns].apply(
            lambda column: column.between(0, 100).all()
        ).all()

        # Check descending ranking.
        sorted_correctly = results[
            "Final_Score"
        ].is_monotonic_decreasing

        # Check duplicate destinations.
        no_duplicates = not results[
            "Destination"
        ].duplicated().any()

        print("\nVALIDATION:")
        print(f"Scores between 0 and 100: {scores_valid}")
        print(f"Sorted by final score: {sorted_correctly}")
        print(f"No duplicate destinations: {no_duplicates}")

        passed = (
            scores_valid
            and sorted_correctly
            and no_duplicates
        )

        print("\nTEST STATUS:", "PASSED" if passed else "FAILED")

        return passed

    except Exception as error:
        print("\nTEST ERROR:", repr(error))
        return False


def main():

    print("\nDATASET INFORMATION")
    print("-" * 65)
    print("Total destinations:", len(df))
    print("Dataset columns:", len(df.columns))

    print("\nAVAILABLE REGIONS:")
    print(sorted(df["Region"].dropna().unique().tolist()))

    print("\nAVAILABLE ACCESSIBILITY:")
    print(sorted(df["Accessibility"].dropna().unique().tolist()))

    # These are test profiles, not assumptions about every destination.
    tests = [
        (
            "Trip type only",
            {"trip_type": "Adventure"},
        ),
        (
            "Region only",
            {"region": "North India"},
        ),
        (
            "Accessibility only",
            {"accessibility": "Moderate"},
        ),
        (
            "Ideal for only",
            {"ideal_for": "Families"},
        ),
        (
            "Activity only",
            {"activity": "Trekking"},
        ),
        (
            "Season only",
            {"season": "Winter"},
        ),
        (
            "Multiple preferences",
            {
                "trip_type": "Adventure",
                "accessibility": "Moderate",
                "activity": "Trekking",
                "days": 5,
            },
        ),
        (
            "No preferences",
            {},
        ),
    ]

    passed_count = 0

    for name, preferences in tests:
        if run_test(name, preferences):
            passed_count += 1

    print("\n" + "=" * 65)
    print("FINAL TEST SUMMARY")
    print("=" * 65)
    print(f"Passed: {passed_count}/{len(tests)}")
    print(f"Failed or no recommendations: {len(tests) - passed_count}")


if __name__ == "__main__":
    main()
