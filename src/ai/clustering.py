
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2

import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.ai.text import make_text


# Clustering configuration
MAX_DISTANCE_KM = 2.0
MAX_TIME_HOURS = 6.0
MIN_SAMPLES = 2

EARTH_RADIUS_KM = 6371.0


def to_number(value):
    """Convert a value to float safely."""
    try:
        if value is None or value == "":
            return None

        number = float(value)

        if not np.isfinite(number):
            return None

        return number

    except (ValueError, TypeError):
        return None


def parse_datetime(value):
    """Parse an ISO date string safely."""
    if not value:
        return None

    try:
        return datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
    except (ValueError, TypeError):
        return None


def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate geographic distance in kilometers."""

    lat1, lon1, lat2, lon2 = map(
        radians,
        [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2)
        * sin(dlon / 2) ** 2
    )

    return 2 * EARTH_RADIUS_KM * atan2(
        sqrt(a),
        sqrt(1 - a)
    )


def time_difference_hours(date1, date2):
    """Calculate time difference in hours."""

    dt1 = parse_datetime(date1)
    dt2 = parse_datetime(date2)

    if dt1 is None or dt2 is None:
        return None

    if dt1.tzinfo is None and dt2.tzinfo is not None:
        dt1 = dt1.replace(tzinfo=dt2.tzinfo)

    elif dt2.tzinfo is None and dt1.tzinfo is not None:
        dt2 = dt2.replace(tzinfo=dt1.tzinfo)

    return abs((dt1 - dt2).total_seconds()) / 3600


def build_similarity_matrix(records):
    """Build TF-IDF text similarity matrix."""

    texts = [
        make_text(record)
        for record in records
    ]

    try:
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1
        )

        matrix = vectorizer.fit_transform(texts)

        return cosine_similarity(matrix)

    except ValueError:
        return np.zeros(
            (len(records), len(records))
        )


def build_distance_matrix(records):
    """
    Build a custom distance matrix.

    Geographic distance, time difference and text similarity
    are combined into a clustering distance.
    """

    count = len(records)

    similarity_matrix = build_similarity_matrix(records)

    distance_matrix = np.ones((count, count))

    for i in range(count):
        distance_matrix[i, i] = 0.0

        for j in range(i + 1, count):

            a = records[i]
            b = records[j]

            lat1 = to_number(a.get("latitude"))
            lon1 = to_number(a.get("longitude"))

            lat2 = to_number(b.get("latitude"))
            lon2 = to_number(b.get("longitude"))

            # Coordinates are required for geographic clustering
            if None in (lat1, lon1, lat2, lon2):
                continue

            geographic_distance = haversine_distance(
                lat1, lon1, lat2, lon2
            )

            # Reject reports outside geographic radius
            if geographic_distance > MAX_DISTANCE_KM:
                continue

            time_hours = time_difference_hours(
                a.get("created_at"),
                b.get("created_at")
            )

            # Reject reports outside time window
            if time_hours is None:
                continue

            if time_hours > MAX_TIME_HOURS:
                continue

            text_similarity = float(
                similarity_matrix[i, j]
            )

            # Require some textual similarity
            if text_similarity < 0.10:
                continue

            geographic_score = (
                geographic_distance / MAX_DISTANCE_KM
            )

            temporal_score = (
                time_hours / MAX_TIME_HOURS
            )

            text_distance = 1.0 - text_similarity

            combined_distance = (
                0.35 * geographic_score
                + 0.25 * temporal_score
                + 0.40 * text_distance
            )

            distance_matrix[i, j] = combined_distance
            distance_matrix[j, i] = combined_distance

    return distance_matrix


def cluster_incidents(
    records,
    eps=0.35,
    min_samples=MIN_SAMPLES
):
    """
    Group potentially related reports into incident clusters.

    Reports without coordinates or valid timestamps
    are not assigned to a cluster.
    """

    if len(records) < min_samples:
        return {
            "clusters": [],
            "noise": records,
            "total_clusters": 0,
            "total_reports": len(records)
        }

    valid_records = []

    for record in records:

        lat = to_number(record.get("latitude"))
        lon = to_number(record.get("longitude"))

        date = parse_datetime(record.get("created_at"))

        if (
            lat is not None
            and lon is not None
            and date is not None
        ):
            valid_records.append(record)

    if len(valid_records) < min_samples:
        return {
            "clusters": [],
            "noise": records,
            "total_clusters": 0,
            "total_reports": len(records)
        }

    distance_matrix = build_distance_matrix(
        valid_records
    )

    model = DBSCAN(
        eps=eps,
        min_samples=min_samples,
        metric="precomputed"
    )

    labels = model.fit_predict(distance_matrix)

    grouped = {}

    for record, label in zip(valid_records, labels):

        if label == -1:
            continue

        grouped.setdefault(
            int(label),
            []
        ).append(record)

    clusters = []

    for cluster_id, cluster_records in grouped.items():

        scores = []

        for i in range(len(cluster_records)):
            for j in range(i + 1, len(cluster_records)):

                a = cluster_records[i]
                b = cluster_records[j]

                distance = haversine_distance(
                    float(a["latitude"]),
                    float(a["longitude"]),
                    float(b["latitude"]),
                    float(b["longitude"])
                )

                scores.append(distance)

        average_distance = (
            sum(scores) / len(scores)
            if scores else 0.0
        )

        clusters.append({
            "cluster_id": cluster_id,
            "report_count": len(cluster_records),
            "reports": cluster_records,
            "average_distance_km": round(
                average_distance, 3
            )
        })

    noise_ids = {
        record["id"]
        for record, label in zip(valid_records, labels)
        if label == -1
    }

    valid_ids = {
        record["id"]
        for record in valid_records
    }

    noise = [
        record
        for record in records
        if (
            record["id"] in noise_ids
            or record["id"] not in valid_ids
        )
    ]

    clusters.sort(
        key=lambda item: item["report_count"],
        reverse=True
    )

    return {
        "clusters": clusters,
        "noise": noise,
        "total_clusters": len(clusters),
        "total_reports": len(records)
    }
