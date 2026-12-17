
import pandas as pd


def prepare_analytics_dataframe(records):
    """Convert incident records into a clean analytics DataFrame."""
    if not records:
        return pd.DataFrame(
            columns=[
                "id", "created_at", "description",
                "category", "location", "priority"
            ]
        )

    df = pd.DataFrame(records)

    for column in [
        "id", "created_at", "description",
        "category", "location", "priority"
    ]:
        if column not in df.columns:
            df[column] = None

    df["created_at"] = pd.to_datetime(
        df["created_at"], errors="coerce", utc=True
    )

    for column in ["category", "location", "priority"]:
        df[column] = (
            df[column]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
            .replace("", "Unknown")
        )

    return df


def get_incident_trends(df, frequency="D"):
    """Count incidents over time."""
    valid = df.dropna(subset=["created_at"]).copy()

    if valid.empty:
        return pd.DataFrame(columns=["period", "incidents"])

    trends = (
        valid.set_index("created_at")
        .resample(frequency)
        .size()
        .reset_index(name="incidents")
    )

    trends = trends.rename(columns={"created_at": "period"})
    return trends


def get_top_locations(df, limit=10):
    """Return the most frequently reported locations."""
    if df.empty:
        return pd.DataFrame(columns=["location", "incidents"])

    return (
        df.groupby("location")
        .size()
        .reset_index(name="incidents")
        .sort_values("incidents", ascending=False)
        .head(limit)
        .reset_index(drop=True)
    )


def get_top_categories(df, limit=10):
    """Return the most common incident categories."""
    if df.empty:
        return pd.DataFrame(columns=["category", "incidents"])

    return (
        df.groupby("category")
        .size()
        .reset_index(name="incidents")
        .sort_values("incidents", ascending=False)
        .head(limit)
        .reset_index(drop=True)
    )


def get_priority_distribution(df):
    """Count incidents by their recorded priority."""
    if df.empty:
        return pd.DataFrame(columns=["priority", "incidents"])

    return (
        df.groupby("priority")
        .size()
        .reset_index(name="incidents")
        .sort_values("incidents", ascending=False)
        .reset_index(drop=True)
    )


def detect_incident_spikes(df, frequency="D", threshold=2.0):
    """
    Flag periods whose incident count is above:
    mean + threshold * standard deviation.

    This is a simple statistical alert, not a trained ML model.
    """
    trends = get_incident_trends(df, frequency)

    if len(trends) < 3:
        trends["is_spike"] = False
        trends["baseline"] = None
        return trends

    mean_count = trends["incidents"].mean()
    std_count = trends["incidents"].std(ddof=0)
    baseline = mean_count + (threshold * std_count)

    trends["baseline"] = baseline
    trends["is_spike"] = trends["incidents"] > baseline

    return trends
