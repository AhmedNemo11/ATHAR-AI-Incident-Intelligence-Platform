
"""
ATHAR AI - Duplicate Reports Detection
"""

def find_duplicate_candidates(
    correlations,
    min_final_score=0.95,
    min_text_score=0.90,
    min_location_score=0.80,
    min_time_score=0.80
):
    duplicates = []

    for item in correlations:

        final_score = item.get("score", 0) or 0
        text_score = item.get("text_score", 0) or 0
        location_score = item.get("location_score")
        time_score = item.get("time_score")

        if location_score is None or time_score is None:
            continue

        if (
            final_score >= min_final_score
            and text_score >= min_text_score
            and location_score >= min_location_score
            and time_score >= min_time_score
        ):
            duplicates.append({
                "report_a_id": item.get("left_id"),
                "report_b_id": item.get("right_id"),
                "report_a_text": item.get("left_text"),
                "report_b_text": item.get("right_text"),
                "final_score": round(final_score * 100, 2),
                "text_score": round(text_score * 100, 2),
                "location_score": round(location_score * 100, 2),
                "time_score": round(time_score * 100, 2),
                "distance_km": item.get("distance_km"),
                "time_diff_hours": item.get("time_diff_hours"),
                "reasons": item.get("reasons", [])
            })

    duplicates.sort(
        key=lambda x: x["final_score"],
        reverse=True
    )

    return duplicates
