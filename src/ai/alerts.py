
import pandas as pd


HIGH_PRIORITY_VALUES = {
    "high", "critical", "urgent", "emergency"
}


def generate_smart_alerts(records, spike_threshold=2.0):
    """
    Generate rule-based alerts from stored incident records.
    Returns a list of alert dictionaries.
    """
    alerts = []

    if not records:
        return alerts

    df = pd.DataFrame(records)

    if df.empty:
        return alerts

    # Ensure expected columns exist.
    for column in ["id", "created_at", "priority", "category", "location"]:
        if column not in df.columns:
            df[column] = None

    # 1. High-priority reports.
    priority = (
        df["priority"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    high_risk_reports = df[priority.isin(HIGH_PRIORITY_VALUES)]

    for _, report in high_risk_reports.iterrows():
        alerts.append({
            "type": "High Priority",
            "severity": "High",
            "title": "High-priority report requires review",
            "message": (
                f"Report #{report['id']} has priority "
                f"{report['priority']}."
            ),
            "report_id": report["id"],
            "category": report["category"],
            "location": report["location"],
        })

    # 2. Incident volume spike detection.
    df["created_at"] = pd.to_datetime(
        df["created_at"], errors="coerce", utc=True
    )

    dated = df.dropna(subset=["created_at"]).copy()

    if len(dated) >= 3:
        daily_counts = (
            dated.set_index("created_at")
            .resample("D")
            .size()
        )

        if len(daily_counts) >= 3:
            mean_count = daily_counts.mean()
            std_count = daily_counts.std(ddof=0)
            threshold = mean_count + spike_threshold * std_count

            latest_day = daily_counts.index.max()
            latest_count = int(daily_counts.loc[latest_day])

            if latest_count > threshold:
                alerts.append({
                    "type": "Incident Spike",
                    "severity": "Warning",
                    "title": "Unusual increase in incident reports",
                    "message": (
                        f"{latest_count} reports were recorded on "
                        f"{latest_day.strftime('%Y-%m-%d')}. "
                        f"This is above the statistical baseline "
                        f"of {threshold:.1f} reports."
                    ),
                    "report_id": None,
                    "category": "Multiple",
                    "location": "Multiple",
                })

    return alerts
