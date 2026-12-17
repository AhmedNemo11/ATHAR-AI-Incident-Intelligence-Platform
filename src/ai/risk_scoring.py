
def calculate_risk_score(
    priority,
    related_reports_count=0,
    location_reports_count=0,
    correlation_score=0.0
):
    """
    Calculate an incident risk score from 0 to 100.

    This is a rule-based scoring baseline, not a trained AI model.
    """

    # 1. Priority score (maximum 40 points)
    priority_scores = {
        "low": 5,
        "medium": 20,
        "normal": 25,
        "high": 35,
        "critical": 40,
        "urgent": 40
    }

    priority_value = str(priority or "low").strip().lower()
    priority_score = priority_scores.get(priority_value, 10)

    # 2. Related reports score (maximum 25 points)
    related_score = min(max(int(related_reports_count), 0) * 5, 25)

    # 3. Location activity score (maximum 20 points)
    location_score = min(max(int(location_reports_count), 0) * 2, 20)

    # 4. Correlation score (maximum 15 points)
    correlation_value = max(0.0, min(float(correlation_score), 1.0))
    correlation_points = correlation_value * 15

    # Final score
    total_score = (
        priority_score
        + related_score
        + location_score
        + correlation_points
    )

    total_score = round(min(total_score, 100), 1)

    # Risk classification
    if total_score >= 80:
        risk_level = "Critical"
    elif total_score >= 60:
        risk_level = "High"
    elif total_score >= 35:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "risk_score": total_score,
        "risk_level": risk_level,
        "priority_score": priority_score,
        "related_score": related_score,
        "location_score": location_score,
        "correlation_score": round(correlation_points, 1)
    }
