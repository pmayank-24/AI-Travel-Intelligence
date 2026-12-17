
import re


def clean_itinerary_text(text):
    """Remove source markers and normalize whitespace."""
    if text is None:
        return ""

    text = str(text)
    text = re.sub(r"\[web:[^\]]+\]", "", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r";(?=\S)", "; ", text)
    text = re.sub(r":(?=\S)", ": ", text)

    return text.strip()


def get_suggested_itinerary(destination_row):
    """Return the dataset's suggested itinerary."""
    return clean_itinerary_text(
        destination_row.get("Suggested_Itinerary", "")
    )


DAY_PATTERN = re.compile(
    r"\bDay\s+(\d+)\s*(?:([-–—])\s*(\d+)|(\+))?\s*:",
    re.IGNORECASE
)


def split_itinerary_alternatives(itinerary_text):
    """
    Split separate itinerary sequences when a new Day 1 begins.
    Preserve the original wording of each sequence.
    """
    text = clean_itinerary_text(itinerary_text)

    if not text:
        return []

    matches = list(DAY_PATTERN.finditer(text))

    if not matches:
        return [{
            "title": "General travel guidance",
            "text": text,
            "is_guidance": True
        }]

    starts = [0]

    for match in matches:
        if int(match.group(1)) == 1 and match.start() > 0:
            starts.append(match.start())

    starts = sorted(set(starts))

    alternatives = []

    for index, start in enumerate(starts):
        end = (
            starts[index + 1]
            if index + 1 < len(starts)
            else len(text)
        )

        segment = text[start:end].strip(" ;.-")

        if segment:
            alternatives.append({
                "title": (
                    "Original itinerary"
                    if index == 0
                    else f"Alternative {index + 1}"
                ),
                "text": segment,
                "is_guidance": False
            })

    return alternatives


def parse_itinerary_days(itinerary_text):
    """Parse numbered days, ranges and extended-day notation."""
    text = clean_itinerary_text(itinerary_text)

    if not text:
        return []

    matches = list(DAY_PATTERN.finditer(text))

    if not matches:
        return []

    parsed_days = []

    for index, match in enumerate(matches):
        start_day = int(match.group(1))

        if match.group(4):
            end_day = None
            extends = True
        else:
            end_day = int(match.group(3) or start_day)
            extends = False

        if start_day < 1:
            continue

        if end_day is not None and end_day < start_day:
            continue

        end_position = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(text)
        )

        description = text[match.end():end_position].strip(" ;,-")

        if description:
            parsed_days.append({
                "start_day": start_day,
                "end_day": end_day,
                "title": description,
                "extends": extends
            })

    return parsed_days


def _build_itinerary_blocks(parsed_days, requested_days):
    """Build display blocks without inventing activities."""
    blocks = []
    covered_days = set()

    for plan in parsed_days:
        start = max(1, plan["start_day"])

        source_end = (
            requested_days
            if plan.get("extends")
            else plan["end_day"]
        )

        end = min(requested_days, source_end)

        if start > end:
            continue

        available = [
            day for day in range(start, end + 1)
            if day not in covered_days
        ]

        if not available:
            continue

        run_start = previous = available[0]

        for day in available[1:] + [None]:
            if day is not None and day == previous + 1:
                previous = day
                continue

            run_end = previous

            label = (
                str(run_start)
                if run_start == run_end
                else f"{run_start}–{run_end}"
            )

            blocks.append({
                "start_day": run_start,
                "end_day": run_end,
                "day_label": label,
                "title": plan["title"],
                "activities": plan["title"],
                "is_flexible": False
            })

            covered_days.update(range(run_start, run_end + 1))

            if day is not None:
                run_start = previous = day

    missing_days = [
        day for day in range(1, requested_days + 1)
        if day not in covered_days
    ]

    if missing_days:
        run_start = previous = missing_days[0]

        for day in missing_days[1:] + [None]:
            if day is not None and day == previous + 1:
                previous = day
                continue

            run_end = previous

            label = (
                str(run_start)
                if run_start == run_end
                else f"{run_start}–{run_end}"
            )

            fallback = (
                "Flexible buffer time. The dataset does not specify "
                "activities for this day; use it for rest, weather or "
                "transport delays, or optional local exploration after "
                "checking current conditions."
            )

            blocks.append({
                "start_day": run_start,
                "end_day": run_end,
                "day_label": label,
                "title": fallback,
                "activities": fallback,
                "is_flexible": True
            })

            if day is not None:
                run_start = previous = day

    return sorted(blocks, key=lambda item: item["start_day"])


def generate_itinerary(destination_row, requested_days):
    """Generate requested-length itinerary alternatives."""
    try:
        requested_days = max(1, int(requested_days))
    except (TypeError, ValueError):
        requested_days = 1

    original = get_suggested_itinerary(destination_row)

    source_alternatives = split_itinerary_alternatives(original)

    alternatives = []

    for index, source in enumerate(source_alternatives):
        if source["is_guidance"]:
            alternatives.append({
                "title": source["title"],
                "is_guidance": True,
                "guidance": source["text"],
                "itinerary_blocks": [],
                "itinerary": []
            })
            continue

        parsed = parse_itinerary_days(source["text"])

        blocks = _build_itinerary_blocks(
            parsed,
            requested_days
        )

        expanded = []

        for block in blocks:
            for day in range(
                block["start_day"],
                block["end_day"] + 1
            ):
                expanded.append({
                    "day": day,
                    "activities": block["activities"],
                    "is_flexible": block["is_flexible"]
                })

        alternatives.append({
            "title": source["title"],
            "is_guidance": False,
            "guidance": "",
            "itinerary_blocks": blocks,
            "itinerary": expanded
        })

    primary = next(
        (
            item for item in alternatives
            if not item["is_guidance"]
        ),
        None
    )

    return {
        "days": requested_days,
        "alternatives": alternatives,
        "itinerary": primary["itinerary"] if primary else [],
        "itinerary_blocks": (
            primary["itinerary_blocks"] if primary else []
        ),
        "source": (
            "Dataset itinerary alternatives with flexible days"
            if alternatives
            else "No itinerary available in dataset"
        )
    }


def get_itinerary_summary(destination_row, requested_days):
    """Return itinerary alternatives and compatibility fields."""
    original = get_suggested_itinerary(destination_row)

    alternatives = split_itinerary_alternatives(original)

    parsed = []

    for alternative in alternatives:
        if not alternative["is_guidance"]:
            parsed.extend(
                parse_itinerary_days(alternative["text"])
            )

    generated = generate_itinerary(
        destination_row,
        requested_days
    )

    return {
        "original_itinerary": original,
        "available_plan_days": parsed,
        "requested_days": generated["days"],
        "generated_itinerary": generated["itinerary"],
        "generated_itinerary_blocks": generated["itinerary_blocks"],
        "alternatives": generated["alternatives"],
        "source": generated["source"]
    }


if __name__ == "__main__":
    import pandas as pd
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]

    dataset_path = (
        project_root
        / "data"
        / "processed"
        / "master_tourism_dataset.csv"
    )

    df = pd.read_csv(dataset_path)

    for destination_name in [
        "Ladakh (Leh)",
        "Coorg (Kodagu)",
        "Varanasi (Kashi)"
    ]:
        matches = df[df["Destination"] == destination_name]

        if matches.empty:
            print(f"\n{destination_name} not found.")
            continue

        summary = get_itinerary_summary(
            matches.iloc[0].to_dict(),
            5
        )

        print(f"\n{'=' * 60}")
        print(destination_name)
        print(f"{summary['requested_days']} requested days")

        for index, alternative in enumerate(
            summary["alternatives"],
            start=1
        ):
            print(f"\nOption {index}: {alternative['title']}")

            if alternative["is_guidance"]:
                print(alternative["guidance"])
                continue

            for block in alternative["itinerary_blocks"]:
                print(
                    f"Days {block['day_label']}: "
                    f"{block['activities']}"
                )
