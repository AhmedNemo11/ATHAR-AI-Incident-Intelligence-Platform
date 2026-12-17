
import pandas as pd


def filter_reports(
    records,
    search_query="",
    report_id="",
    category="All",
    location="All",
    priority="All",
    status="All",
):
    """Filter incident reports using multiple search criteria."""

    if records is None or len(records) == 0:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    if df.empty:
        return df

    expected_columns = [
        "id", "description", "category",
        "location", "priority", "status", "created_at"
    ]

    for column in expected_columns:
        if column not in df.columns:
            df[column] = ""

    # General text search
    if search_query.strip():
        searchable = (
            df["description"].fillna("").astype(str) + " " +
            df["category"].fillna("").astype(str) + " " +
            df["location"].fillna("").astype(str) + " " +
            df["id"].fillna("").astype(str)
        )

        df = df[
            searchable.str.contains(
                search_query.strip(),
                case=False,
                na=False,
                regex=False
            )
        ]

    # Exact report ID search
    if report_id.strip():
        df = df[
            df["id"].astype(str).str.contains(
                report_id.strip(),
                case=False,
                na=False,
                regex=False
            )
        ]

    filters = {
        "category": category,
        "location": location,
        "priority": priority,
        "status": status,
    }

    for column, selected_value in filters.items():
        if selected_value != "All":
            df = df[
                df[column].fillna("").astype(str) == selected_value
            ]

    return df.reset_index(drop=True)
