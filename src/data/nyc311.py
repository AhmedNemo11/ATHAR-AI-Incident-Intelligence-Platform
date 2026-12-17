
import requests
import pandas as pd


API_URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"


def fetch_nyc311(limit=100):

    params = {
        "$select": (
            "unique_key,created_date,complaint_type,descriptor,"
            "borough,incident_zip,latitude,longitude,status"
        ),
        "$where": (
            "created_date >= '2025-01-01T00:00:00' "
            "AND descriptor IS NOT NULL"
        ),
        "$order": "created_date DESC",
        "$limit": int(limit)
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    if not data:
        return pd.DataFrame()

    df = pd.DataFrame(data)

    # Combine complaint type and descriptor
    def combine_description(row):

        parts = [
            row.get("complaint_type"),
            row.get("descriptor")
        ]

        parts = [
            str(value)
            for value in parts
            if pd.notna(value) and str(value).strip()
        ]

        return " - ".join(parts)

    df["description"] = df.apply(
        combine_description,
        axis=1
    )

    # Build location text
    df["location"] = df.apply(
        lambda row: ", ".join(
            str(value)
            for value in [
                row.get("borough"),
                row.get("incident_zip")
            ]
            if pd.notna(value) and str(value).strip()
        ),
        axis=1
    )

    # Convert coordinates to numeric values
    df["latitude"] = pd.to_numeric(
        df.get("latitude"),
        errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df.get("longitude"),
        errors="coerce"
    )

    # Prepare database fields
    df["priority"] = "Normal"
    df["language"] = "English"
    df["source"] = "NYC Open Data 311"

    df["external_id"] = df["unique_key"].astype(str)
    df["created_at"] = df["created_date"]

    df["category"] = df["complaint_type"]

    df["status"] = df["status"].fillna("Unknown")

    return df[
        [
            "source",
            "external_id",
            "created_at",
            "description",
            "category",
            "location",
            "language",
            "priority",
            "status",
            "latitude",
            "longitude"
        ]
    ]
