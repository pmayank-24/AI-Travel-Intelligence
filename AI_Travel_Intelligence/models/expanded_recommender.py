import os
import re
import numpy as np
import pandas as pd

from sklearn.preprocessing import MultiLabelBinarizer, OneHotEncoder, StandardScaler
from sklearn.neighbors import NearestNeighbors
from scipy.sparse import hstack, csr_matrix


# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "processed", "master_tourism_dataset.csv"
)


# ============================================================
# 2. LOAD DATASET
# ============================================================

df = pd.read_csv(DATA_PATH)

print("====================================")
print("AI TRAVEL INTELLIGENCE RECOMMENDER")
print("====================================")
print(f"Dataset loaded: {len(df)} destinations")
print(f"Dataset shape: {df.shape}")


# ============================================================
# 3. REQUIRED COLUMNS
# ============================================================

REQUIRED_COLUMNS = [
    "Destination",
    "Region",
    "Trip_Types",
    "Best_Seasons",
    "Accessibility",
    "Ideal_For",
    "Activities_Available",
    "Popularity_Score",
    "Minimum_Days",
    "Ideal_Days",
    "Maximum_Days",
]

missing_columns = [c for c in REQUIRED_COLUMNS if c not in df.columns]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")


# ============================================================
# 4. TEXT NORMALIZATION
# ============================================================

def normalize_text(value):
    if value is None:
        return ""

    try:
        if pd.isna(value):
            return ""
    except (TypeError, ValueError):
        pass

    text = str(value).strip().lower()
    text = re.sub(r"[^a-z0-9]", "", text)
    return text


# ============================================================
# 5. MULTI-VALUE DATA
# ============================================================

def split_values(value):
    if value is None:
        return []

    try:
        if pd.isna(value):
            return []
    except (TypeError, ValueError):
        pass

    text = str(value).strip()

    if not text:
        return []

    text = text.replace("|", ";")
    text = text.replace(",", ";")

    return [x.strip() for x in text.split(";") if x.strip()]


# ============================================================
# 6. VALUE MATCHING
# ============================================================

def value_matches(cell_value, requested_value):
    """
    Generic semantic matcher for multi-value dataset fields.

    Handles:
    - exact matches
    - normalized matches
    - partial matches
    - list-like / semicolon-separated values
    - common trip-type and season terminology
    """

    if requested_value is None:
        return True

    if str(requested_value).strip() == "":
        return True

    requested = normalize_text(requested_value)

    if not requested:
        return True

    raw_text = normalize_text(cell_value)
    values = split_values(cell_value)

    # Direct matching
    for value in values:
        normalized_value = normalize_text(value)

        if normalized_value == requested:
            return True

        if requested in normalized_value:
            return True

        if normalized_value in requested:
            return True

    # Also check the complete normalized cell.
    # This handles values such as:
    # "Post-monsoon (October–February)"
    # and list representations.
    if requested in raw_text:
        return True

    # --------------------------------------------------------
    # SEMANTIC TRIP-TYPE GROUPS
    # --------------------------------------------------------

    trip_type_groups = {
        "adventure": [
            "adventure",
            "trekking",
            "hiking",
            "rafting",
            "water sports",
            "watersports",
            "mountaineering",
            "camping",
            "rock climbing",
            "paragliding",
            "skiing",
            "scuba diving",
            "diving",
        ],
        "nature": [
            "nature",
            "rainforest",
            "wildlife",
            "eco",
            "ecotourism",
            "birding",
            "forest",
        ],
        "cultural": [
            "cultural",
            "culture",
            "heritage",
            "religious",
            "spiritual",
            "pilgrimage",
        ],
        "relaxation": [
            "wellness",
            "beach",
            "spa",
            "relaxation",
        ],
    }

    if requested in trip_type_groups:
        for keyword in trip_type_groups[requested]:
            normalized_keyword = normalize_text(keyword)

            for value in values:
                normalized_value = normalize_text(value)

                if (
                    normalized_keyword == normalized_value
                    or normalized_keyword in normalized_value
                    or normalized_value in normalized_keyword
                ):
                    return True

            if normalized_keyword in raw_text:
                return True

    # --------------------------------------------------------
    # SEMANTIC SEASON GROUPS
    # --------------------------------------------------------

    season_groups = {
        "spring": [
            "spring",
            "march",
            "april",
            "may",
        ],
        "summer": [
            "summer",
            "march",
            "april",
            "may",
            "june",
        ],
        "monsoon": [
            "monsoon",
            "rainy",
            "july",
            "august",
            "september",
        ],
        "autumn": [
            "autumn",
            "fall",
            "postmonsoon",
            "october",
            "november",
        ],
        "winter": [
            "winter",
            "november",
            "december",
            "january",
            "february",
        ],
    }

    if requested in season_groups:
        for keyword in season_groups[requested]:
            normalized_keyword = normalize_text(keyword)

            if normalized_keyword in raw_text:
                return True

            for value in values:
                normalized_value = normalize_text(value)

                if normalized_keyword in normalized_value:
                    return True

    return False


# ============================================================
# 7. NUMERIC FEATURES
# ============================================================

numeric_columns = [
    "Popularity_Score",
    "Minimum_Days",
    "Ideal_Days",
    "Maximum_Days",
]

numeric_data = df[numeric_columns].copy()

for column in numeric_columns:
    numeric_data[column] = pd.to_numeric(
        numeric_data[column], errors="coerce"
    )

numeric_data = numeric_data.fillna(numeric_data.median())

scaler = StandardScaler()
numeric_features = scaler.fit_transform(numeric_data)


# ============================================================
# 8. MULTI-LABEL FEATURES
# ============================================================

multi_label_columns = [
    "Trip_Types",
    "Best_Seasons",
    "Ideal_For",
    "Activities_Available",
]

multi_label_encoders = {}
multi_label_features = []

for column in multi_label_columns:
    encoder = MultiLabelBinarizer()

    values = df[column].apply(split_values)
    encoded = encoder.fit_transform(values)

    multi_label_encoders[column] = encoder
    multi_label_features.append(encoded)

multi_label_matrix = np.hstack(multi_label_features)


# ============================================================
# 9. CATEGORICAL FEATURES
# ============================================================

categorical_columns = [
    "Region",
    "Accessibility",
]

categorical_data = df[categorical_columns].fillna("Unknown")

try:
    one_hot_encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=True,
    )
except TypeError:
    one_hot_encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse=True,
    )

categorical_features = one_hot_encoder.fit_transform(categorical_data)


# ============================================================
# 10. FINAL FEATURE MATRIX
# ============================================================

numeric_sparse = csr_matrix(numeric_features)
multi_label_sparse = csr_matrix(multi_label_matrix)

feature_matrix = hstack(
    [
        numeric_sparse,
        multi_label_sparse,
        categorical_features,
    ]
).tocsr()

print(f"Feature matrix shape: {feature_matrix.shape}")


# ============================================================
# 11. USER VECTOR
# ============================================================

# ============================================================
# 11. USER VECTOR
# ============================================================

def create_user_vector(
    trip_type=None,
    region=None,
    season=None,
    accessibility=None,
    ideal_for=None,
    activity=None,
    days=None,
):
    """
    Create a feature vector representing the user's preferences.
    """

    # --------------------------------------------------------
    # NUMERIC PART
    # --------------------------------------------------------

    requested_days = float(days) if days else 5.0

    # Use a neutral popularity value.
    popularity = float(numeric_data["Popularity_Score"].median())

    # Keep a reasonable duration profile around the user's
    # requested trip length.
    minimum_days = max(1.0, requested_days - 2.0)
    ideal_days = requested_days
    maximum_days = requested_days + 2.0

    user_numeric = pd.DataFrame(
        [[
            popularity,
            minimum_days,
            ideal_days,
            maximum_days,
        ]],
        columns=numeric_columns,
    )

    # IMPORTANT:
    # scaler was fitted using a DataFrame with these exact
    # column names, so transform a DataFrame too.
    user_numeric_scaled = scaler.transform(
        user_numeric
    )

    # --------------------------------------------------------
    # MULTI-LABEL PART
    # --------------------------------------------------------

    user_values = {
        "Trip_Types": trip_type,
        "Best_Seasons": season,
        "Ideal_For": ideal_for,
        "Activities_Available": activity,
    }

    multi_vectors = []

    for column in multi_label_columns:

        encoder = multi_label_encoders[column]
        value = user_values[column]

        if value:
            normalized_requested = normalize_text(value)

            matching_classes = [
                cls
                for cls in encoder.classes_
                if matches_requested_preference(column, cls, value)
            ]

            if matching_classes:
                encoded = encoder.transform(
                    [matching_classes]
                )
            else:
                encoded = np.zeros(
                    (1, len(encoder.classes_)),
                    dtype=int,
                )

        else:
            encoded = np.zeros(
                (1, len(encoder.classes_)),
                dtype=int,
            )

        multi_vectors.append(encoded)

    user_multi = np.hstack(multi_vectors)

    # --------------------------------------------------------
    # CATEGORICAL PART
    # --------------------------------------------------------

    user_region = region if region else "Unknown"

    user_accessibility = (
        accessibility
        if accessibility
        else "Unknown"
    )

    user_categorical = pd.DataFrame(
        [[
            user_region,
            user_accessibility,
        ]],
        columns=categorical_columns,
    )

    user_cat_encoded = one_hot_encoder.transform(
        user_categorical
    )

    # --------------------------------------------------------
    # FINAL VECTOR
    # --------------------------------------------------------

    user_vector = hstack(
        [
            csr_matrix(user_numeric_scaled),
            csr_matrix(user_multi),
            user_cat_encoded,
        ]
    ).tocsr()

    return user_vector


def matches_requested_preference(
    column_name,
    cell_value,
    requested_value,
):
    """
    Field-aware matching.

    Region and Accessibility remain exact normalized matches.
    Other fields use semantic matching.
    """

    if requested_value is None:
        return True

    if str(requested_value).strip() == "":
        return True

    requested = normalize_text(requested_value)

    if column_name == "Region":
        return normalize_text(cell_value) == requested

    if column_name == "Accessibility":
        return normalize_text(cell_value) == requested

    # The UI uses "Young adults", while the dataset uses more
    # specific labels such as Backpackers, Trekkers and friend groups.
    # Treat these as semantic equivalents instead of requiring a
    # literal "Young adults" value that does not exist in the data.
    if column_name == "Ideal_For":
        ideal_for_groups = {
            "youngadults": [
                "backpackers", "trekkers", "youngtravellers", "youngtravelers",
                "friends", "friendgroups", "smallfriendgroups", "adventureseekers",
            ],
            "families": ["families", "family"],
            "couples": ["couples", "couple", "honeymooners", "romantictravellers"],
            "solotravellers": [
                "solotraveller", "solotravellers", "solotravelers", "solotravel",
                "independenttravellers", "independenttravelers", "soloexplorers",
            ],
            "naturelovers": [
                "naturelovers", "birders", "birdwatchers", "wildlifelovers",
                "ecotravellers", "outdoorenthusiasts",
            ],
            "adventureseekers": [
                "adventureseekers", "adventuretravellers", "activetravellers",
                "trekkers", "backpackers", "outdoorenthusiasts",
            ],
        }

        if requested == "solotravelers":
            requested = "solotravellers"

        if requested in ideal_for_groups:
            values = split_values(cell_value)

            for value in values:
                normalized_value = normalize_text(value)

                for keyword in ideal_for_groups[requested]:
                    normalized_keyword = normalize_text(keyword)

                    if (
                        normalized_keyword == normalized_value
                        or normalized_keyword in normalized_value
                        or normalized_value in normalized_keyword
                    ):
                        return True

            return False

    if column_name == "Activities_Available":
        activity_groups = {
            "hiking": ["hike", "trek", "walking trail", "nature walk"],
            "sightseeing": ["sightseeing", "tour", "heritage walk", "viewpoint", "monument visit"],
            "watersports": ["water sport", "kayak", "rafting", "snorkel", "diving", "boating"],
            "wildlife": ["wildlife", "safari", "birding", "birdwatching", "naturalist"],
            "camping": ["camping", "camp", "tent stay", "bonfire"],
            "photography": ["photography", "photographer", "photo stops", "photo walk"],
        }
        if requested in activity_groups:
            normalized_cell = normalize_text(cell_value)
            return any(
                normalize_text(keyword) in normalized_cell
                for keyword in activity_groups[requested]
            )

    return value_matches(cell_value, requested_value)


# ============================================================
# 12. STRICT FILTERING
# ============================================================

def filter_destinations(
    df,
    trip_type=None,
    region=None,
    season=None,
    accessibility=None,
    ideal_for=None,
    activity=None,
):
    """
    HARD FILTER:
    Every selected preference must be satisfied.

    Region and Accessibility are exact normalized filters.
    Trip type, season, ideal-for and activity use semantic matching
    where the dataset uses different but related terminology.

    Original dataframe indexes are preserved for feature_matrix.
    """

    filtered = df.copy()

    print()
    print("=" * 50)
    print("STRICT FILTER DEBUG")
    print("=" * 50)
    print(f"Starting destinations: {len(filtered)}")

    required_columns = [
        "Destination",
        "Region",
        "Trip_Types",
        "Best_Seasons",
        "Accessibility",
        "Ideal_For",
        "Activities_Available",
    ]

    missing_columns = [
        c for c in required_columns if c not in filtered.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns missing from dataframe: {missing_columns}"
        )

    # --------------------------------------------------------
    # REGION
    # --------------------------------------------------------

    if region and str(region).strip():
        filtered = filtered[
            filtered["Region"].apply(
                lambda x: matches_requested_preference(
                    "Region", x, region
                )
            )
        ]

        print(
            f"After REGION filter ({region}): "
            f"{len(filtered)} destinations"
        )

        if filtered.empty:
            print("No destinations remain after REGION filter.")
            return filtered

    # --------------------------------------------------------
    # TRIP TYPE
    # --------------------------------------------------------

    if trip_type and str(trip_type).strip():
        filtered = filtered[
            filtered["Trip_Types"].apply(
                lambda x: matches_requested_preference(
                    "Trip_Types", x, trip_type
                )
            )
        ]

        print(
            f"After TRIP TYPE filter ({trip_type}): "
            f"{len(filtered)} destinations"
        )

        if filtered.empty:
            print(
                "No destinations remain after TRIP TYPE filter."
            )
            return filtered

    # --------------------------------------------------------
    # SEASON
    # --------------------------------------------------------

    if season and str(season).strip():
        filtered = filtered[
            filtered["Best_Seasons"].apply(
                lambda x: matches_requested_preference(
                    "Best_Seasons", x, season
                )
            )
        ]

        print(
            f"After SEASON filter ({season}): "
            f"{len(filtered)} destinations"
        )

        if filtered.empty:
            print("No destinations remain after SEASON filter.")
            return filtered

    # --------------------------------------------------------
    # ACCESSIBILITY
    # --------------------------------------------------------

    if accessibility and str(accessibility).strip():
        filtered = filtered[
            filtered["Accessibility"].apply(
                lambda x: matches_requested_preference(
                    "Accessibility", x, accessibility
                )
            )
        ]

        print(
            f"After ACCESSIBILITY filter ({accessibility}): "
            f"{len(filtered)} destinations"
        )

        if filtered.empty:
            print(
                "No destinations remain after ACCESSIBILITY filter."
            )
            return filtered

    # --------------------------------------------------------
    # IDEAL FOR
    # --------------------------------------------------------

    if ideal_for and str(ideal_for).strip():
        filtered = filtered[
            filtered["Ideal_For"].apply(
                lambda x: matches_requested_preference(
                    "Ideal_For", x, ideal_for
                )
            )
        ]

        print(
            f"After IDEAL FOR filter ({ideal_for}): "
            f"{len(filtered)} destinations"
        )

        if filtered.empty:
            print(
                "No destinations remain after IDEAL FOR filter."
            )
            return filtered

    # --------------------------------------------------------
    # ACTIVITY
    # --------------------------------------------------------

    if activity and str(activity).strip():
        filtered = filtered[
            filtered["Activities_Available"].apply(
                lambda x: matches_requested_preference(
                    "Activities_Available", x, activity
                )
            )
        ]

        print(
            f"After ACTIVITY filter ({activity}): "
            f"{len(filtered)} destinations"
        )

        if filtered.empty:
            print(
                "No destinations remain after ACTIVITY filter."
            )
            return filtered

    # DO NOT reset index.
    # Original indexes must stay aligned with feature_matrix.

    print()
    print("=" * 50)
    print(f"FINAL FILTERED DESTINATIONS: {len(filtered)}")

    if not filtered.empty:
        print("Matching destinations:")
        for destination in filtered["Destination"].tolist():
            print(f"  - {destination}")
    else:
        print("NO DESTINATION MATCHED ALL SELECTED PREFERENCES.")

    print("=" * 50)

    return filtered


# ============================================================
# 13. PREFERENCE SCORE
# ============================================================

def calculate_preference_score(
    row,
    trip_type=None,
    region=None,
    season=None,
    accessibility=None,
    ideal_for=None,
    activity=None,
):
    preferences = [
        ("Trip_Types", row["Trip_Types"], trip_type),
        ("Region", row["Region"], region),
        ("Best_Seasons", row["Best_Seasons"], season),
        ("Accessibility", row["Accessibility"], accessibility),
        ("Ideal_For", row["Ideal_For"], ideal_for),
        (
            "Activities_Available",
            row["Activities_Available"],
            activity,
        ),
    ]

    selected_count = 0
    matched_count = 0

    for field, actual, requested in preferences:
        if requested and str(requested).strip():
            selected_count += 1

            if matches_requested_preference(
                field,
                actual,
                requested,
            ):
                matched_count += 1

    if selected_count == 0:
        return 0.0

    return matched_count / selected_count


# ============================================================
# 14. DURATION SCORE
# ============================================================

# ============================================================
# 14. DURATION SCORE
# ============================================================

def calculate_duration_score(row, days):
    """
    Calculate duration compatibility.

    Ideal duration:
        100%

    Duration inside the destination's recommended
    minimum-maximum range:
        70% to 100%

    Duration outside the recommended range:
        progressively lower score
    """

    if days is None:
        return 0.0

    try:
        requested_days = float(days)

        minimum = float(row["Minimum_Days"])
        ideal = float(row["Ideal_Days"])
        maximum = float(row["Maximum_Days"])

    except (TypeError, ValueError):
        return 0.0

    if minimum <= 0 or ideal <= 0 or maximum <= 0:
        return 0.0

    # --------------------------------------------------------
    # EXACT IDEAL DURATION
    # --------------------------------------------------------

    if requested_days == ideal:
        return 1.0

    # --------------------------------------------------------
    # WITHIN RECOMMENDED RANGE
    # --------------------------------------------------------

    if minimum <= requested_days <= maximum:

        # Normalized distance from ideal.
        if requested_days < ideal:

            range_size = max(
                ideal - minimum,
                1.0
            )

        else:

            range_size = max(
                maximum - ideal,
                1.0
            )

        difference = abs(
            requested_days - ideal
        )

        # Score goes from 1.0 at ideal
        # to 0.70 at the edge of range.
        distance_ratio = min(
            difference / range_size,
            1.0
        )

        score = 1.0 - (
            distance_ratio * 0.30
        )

        return max(
            0.70,
            min(1.0, score)
        )

    # --------------------------------------------------------
    # OUTSIDE RECOMMENDED RANGE
    # --------------------------------------------------------

    if requested_days < minimum:

        difference = minimum - requested_days

        score = 0.70 - (
            difference * 0.10
        )

    else:

        difference = requested_days - maximum

        score = 0.70 - (
            difference * 0.10
        )

    return max(
        0.0,
        min(0.69, score)
    )

# ============================================================
# 15. RECOMMENDATION REASON
# ============================================================

def generate_recommendation_reason(
    row,
    trip_type=None,
    region=None,
    season=None,
    accessibility=None,
    ideal_for=None,
    activity=None,
):
    reasons = []

    if trip_type and matches_requested_preference(
        "Trip_Types", row["Trip_Types"], trip_type
    ):
        reasons.append(
            f"matches your {trip_type} trip type"
        )

    if region and matches_requested_preference(
        "Region", row["Region"], region
    ):
        reasons.append(
            f"is located in {region}"
        )

    if season and matches_requested_preference(
        "Best_Seasons", row["Best_Seasons"], season
    ):
        reasons.append(
            f"is suitable for {season}"
        )

    if accessibility and matches_requested_preference(
        "Accessibility",
        row["Accessibility"],
        accessibility,
    ):
        reasons.append(
            f"has {accessibility} accessibility"
        )

    if ideal_for and matches_requested_preference(
        "Ideal_For", row["Ideal_For"], ideal_for
    ):
        reasons.append(
            f"is suitable for {ideal_for}"
        )

    if activity and matches_requested_preference(
        "Activities_Available",
        row["Activities_Available"],
        activity,
    ):
        reasons.append(
            f"offers {activity}"
        )

    if not reasons:
        return "Recommended based on overall destination similarity."

    return "This destination " + ", ".join(reasons) + "."


# ============================================================
# 16. MAIN RECOMMENDATION FUNCTION
# ============================================================

def recommend_destinations(
    trip_type=None,
    region=None,
    season=None,
    accessibility=None,
    ideal_for=None,
    activity=None,
    days=None,
    top_n=5,
):
    print()
    print("------------------------------------")
    print("USER PREFERENCES")
    print("------------------------------------")
    print(f"Trip Type: {trip_type}")
    print(f"Region: {region}")
    print(f"Season: {season}")
    print(f"Accessibility: {accessibility}")
    print(f"Ideal For: {ideal_for}")
    print(f"Activity: {activity}")
    print(f"Days: {days}")

    # --------------------------------------------------------
    # STEP 1: STRICT FILTER
    # --------------------------------------------------------

    filtered_df = filter_destinations(
        df,
        trip_type=trip_type,
        region=region,
        season=season,
        accessibility=accessibility,
        ideal_for=ideal_for,
        activity=activity,
    )

    print(
        f"\nStrict filter results: "
        f"{len(filtered_df)} destinations"
    )

    # --------------------------------------------------------
    # NO EXACT MATCH
    # --------------------------------------------------------

    if filtered_df.empty:
        print()
        print("NO EXACT MATCH FOUND")
        print(
            "No destination satisfies all selected preferences."
        )

        return pd.DataFrame(
            columns=[
                "Destination",
                "State",
                "Region",
                "Similarity_Score",
                "Preference_Match",
                "Duration_Score",
                "Final_Score",
                "Recommendation_Reason",
            ]
        )

    # --------------------------------------------------------
    # SHOW FILTERED DESTINATIONS
    # --------------------------------------------------------

    print()
    print("FILTERED DESTINATIONS")
    print("------------------------------------")

    for destination in filtered_df["Destination"].tolist():
        print(f"- {destination}")

    # --------------------------------------------------------
    # STEP 2: USER VECTOR
    # --------------------------------------------------------

    user_vector = create_user_vector(
        trip_type=trip_type,
        region=region,
        season=season,
        accessibility=accessibility,
        ideal_for=ideal_for,
        activity=activity,
        days=days,
    )

    # --------------------------------------------------------
    # STEP 3: FILTERED FEATURE MATRIX
    # --------------------------------------------------------

    # Keep original dataframe indexes.
    filtered_indices = filtered_df.index.to_numpy()

    candidate_matrix = feature_matrix[
        filtered_indices
    ]

    # --------------------------------------------------------
    # STEP 4: KNN
    # --------------------------------------------------------

    number_of_neighbors = min(
        top_n,
        len(filtered_df)
    )

    knn = NearestNeighbors(
        n_neighbors=number_of_neighbors,
        metric="cosine",
    )

    knn.fit(candidate_matrix)

    distances, indices = knn.kneighbors(user_vector)

    # --------------------------------------------------------
    # STEP 5: BUILD RESULTS
    # --------------------------------------------------------

    results = []

    for distance, local_index in zip(
        distances[0],
        indices[0]
    ):
        row = filtered_df.iloc[local_index]

        similarity_score = max(
            0.0,
            min(1.0, 1 - distance)
        )

        preference_match = calculate_preference_score(
            row,
            trip_type=trip_type,
            region=region,
            season=season,
            accessibility=accessibility,
            ideal_for=ideal_for,
            activity=activity,
        )

        duration_score = calculate_duration_score(
            row,
            days
        )

        final_score = (
            similarity_score * 0.40
           + preference_match * 0.40
            + duration_score * 0.20
        )

        reason = generate_recommendation_reason(
            row,
            trip_type=trip_type,
            region=region,
            season=season,
            accessibility=accessibility,
            ideal_for=ideal_for,
            activity=activity,
        )

        results.append({
            "Destination": row["Destination"],
            "State": row["State"],
            "Region": row["Region"],
            "Similarity_Score": round(
                similarity_score * 100, 2
            ),
            "Preference_Match": round(
                preference_match * 100, 2
            ),
            "Duration_Score": round(
                duration_score * 100, 2
            ),
            "Final_Score": round(
                final_score * 100, 2
            ),
            "Recommendation_Reason": reason,

            "Minimum_Days": row["Minimum_Days"],
            "Maximum_Days": row["Maximum_Days"],
            "Popularity_Score": row["Popularity_Score"],

            "Budget_Category": row["Budget_Category"],
            "Mid_Range_Category": row["Mid_Range_Category"],
            "Luxury_Category": row["Luxury_Category"],
            })

    # --------------------------------------------------------
    # STEP 6: SORT
    # --------------------------------------------------------

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="Final_Score",
        ascending=False
    ).reset_index(drop=True)

    return results_df.head(top_n)


# ============================================================
# 17. TESTING
# ============================================================

if __name__ == "__main__":

    print()
    print("Testing strict recommendation system...")

    results = recommend_destinations(
        trip_type="Adventure",
        region="South India",
        season="Autumn",
        accessibility="Moderate",
        ideal_for="Young adults",
        activity="Trekking",
        days=5,
        top_n=5,
    )

    print()
    print("====================================")
    print("RECOMMENDATION RESULTS")
    print("====================================")

    if results.empty:
        print()
        print("NO EXACT MATCH FOUND")
        print()
        print("Try changing one or more preferences.")

    else:
        print()

        for index, row in results.iterrows():
            print(
                f"{index + 1}. {row['Destination']}"
            )
            print(
                f"   State: {row['State']}"
            )
            print(
                f"   Region: {row['Region']}"
            )
            print(
                f"   Similarity: {row['Similarity_Score']}%"
            )
            print(
                f"   Preference Match: "
                f"{row['Preference_Match']}%"
            )
            print(
                f"   Duration Score: "
                f"{row['Duration_Score']}%"
            )
            print(
                f"   Final Score: "
                f"{row['Final_Score']}%"
            )
            print(
                f"   Reason: "
                f"{row['Recommendation_Reason']}"
            )
            print("------------------------------------")
