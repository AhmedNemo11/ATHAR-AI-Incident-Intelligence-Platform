
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.ai.text import make_text


# Correlation settings
MAX_DISTANCE_KM = 5.0
MAX_TIME_HOURS = 6.0

WEIGHTS = {
    "text": 0.40,
    "location": 0.35,
    "time": 0.25
}


def to_number(value):
    """Convert a value to float safely."""
    try:
        if value is None or value == "":
            return None

        number = float(value)

        if number != number:
            return None

        return number

    except (ValueError, TypeError):
        return None


def parse_datetime(value):
    """Convert a date string into a datetime object."""
    if not value:
        return None

    try:
        value = str(value).replace("Z", "+00:00")
        return datetime.fromisoformat(value)

    except (ValueError, TypeError):
        return None


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in kilometers."""
    earth_radius = 6371.0

    lat1 = radians(lat1)
    lon1 = radians(lon1)
    lat2 = radians(lat2)
    lon2 = radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return earth_radius * c


def calculate_time_difference(date1, date2):
    """Return the absolute time difference in hours."""
    dt1 = parse_datetime(date1)
    dt2 = parse_datetime(date2)

    if dt1 is None or dt2 is None:
        return None

    # Handle dates with and without timezone information
    if dt1.tzinfo is None and dt2.tzinfo is not None:
        dt1 = dt1.replace(tzinfo=dt2.tzinfo)

    elif dt2.tzinfo is None and dt1.tzinfo is not None:
        dt2 = dt2.replace(tzinfo=dt1.tzinfo)

    return abs((dt1 - dt2).total_seconds()) / 3600


def find_related_reports(records, threshold=0.35):
    """
    Find potentially related reports using:
    1. Text similarity
    2. Geographic proximity
    3. Time proximity
    """

    if len(records) < 2:
        return []

    texts = [make_text(record) for record in records]

    # Calculate TF-IDF text similarity
    try:
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1
        )

        matrix = vectorizer.fit_transform(texts)
        text_matrix = cosine_similarity(matrix)

    except ValueError:
        # Handle empty text or empty vocabulary
        text_matrix = [
            [0.0 for _ in records]
            for _ in records
        ]

    matches = []

    for i in range(len(records)):
        for j in range(i + 1, len(records)):

            report_a = records[i]
            report_b = records[j]

            factors = {}
            details = {}

            # 1. Text similarity
            text_score = float(text_matrix[i][j])

            factors["text"] = text_score

            # 2. Location proximity
            lat1 = to_number(report_a.get("latitude"))
            lon1 = to_number(report_a.get("longitude"))
            lat2 = to_number(report_b.get("latitude"))
            lon2 = to_number(report_b.get("longitude"))

            distance_km = None

            if None not in (lat1, lon1, lat2, lon2):

                distance_km = calculate_distance(
                    lat1, lon1, lat2, lon2
                )

                location_score = max(
                    0.0,
                    1.0 - distance_km / MAX_DISTANCE_KM
                )

                factors["location"] = location_score

            # 3. Time proximity
            time_diff_hours = calculate_time_difference(
                report_a.get("created_at"),
                report_b.get("created_at")
            )

            if time_diff_hours is not None:

                time_score = max(
                    0.0,
                    1.0 - time_diff_hours / MAX_TIME_HOURS
                )

                factors["time"] = time_score

            # Recalculate weights when some information is missing
            available_weight = sum(
                WEIGHTS[name] for name in factors
            )

            if available_weight == 0:
                continue

            final_score = sum(
                factors[name] * WEIGHTS[name]
                for name in factors
            ) / available_weight

            if final_score < threshold:
                continue

            # Explain why the reports were connected
            reasons = []

            if text_score >= 0.30:
                reasons.append("Similar report descriptions")

            if distance_km is not None:
                if distance_km <= MAX_DISTANCE_KM:
                    reasons.append("Reports are geographically close")

            if time_diff_hours is not None:
                if time_diff_hours <= MAX_TIME_HOURS:
                    reasons.append("Reports occurred close in time")

            matches.append({
                "left_id": report_a["id"],
                "right_id": report_b["id"],

                "left_text": texts[i],
                "right_text": texts[j],

                "score": round(final_score, 4),

                "text_score": round(text_score, 4),

                "location_score": round(
                    factors.get("location", 0.0), 4
                ),

                "time_score": round(
                    factors.get("time", 0.0), 4
                ),

                "distance_km": (
                    round(distance_km, 2)
                    if distance_km is not None
                    else None
                ),

                "time_diff_hours": (
                    round(time_diff_hours, 2)
                    if time_diff_hours is not None
                    else None
                ),

                "reasons": reasons
            })

    return sorted(
        matches,
        key=lambda item: item["score"],
        reverse=True
    )
