
import unittest
import pandas as pd

from src.ai.analytics import (
    prepare_analytics_dataframe,
    get_incident_trends,
    get_top_locations,
    get_top_categories,
    get_priority_distribution,
    detect_incident_spikes,
)

from src.ai.alerts import generate_smart_alerts
from src.ai.advanced_search import filter_reports
from src.ai.reports import (
    prepare_report_dataframe,
    export_to_csv,
    export_to_pdf,
)


SAMPLE_REPORTS = [
    {
        "id": 1,
        "created_at": "2026-12-10T10:00:00",
        "description": "Water leakage in building",
        "category": "Water",
        "location": "Cairo",
        "priority": "High",
        "status": "Open",
    },
    {
        "id": 2,
        "created_at": "2026-12-11T11:00:00",
        "description": "Road damage",
        "category": "Road",
        "location": "Giza",
        "priority": "Normal",
        "status": "Closed",
    },
    {
        "id": 3,
        "created_at": "2026-12-12T12:00:00",
        "description": "Water leakage again",
        "category": "Water",
        "location": "Cairo",
        "priority": "Normal",
        "status": "Open",
    },
]


class TestAtharFeatures(unittest.TestCase):

    def test_analytics_dataframe(self):
        df = prepare_analytics_dataframe(SAMPLE_REPORTS)

        self.assertEqual(len(df), 3)
        self.assertIn("created_at", df.columns)
        self.assertTrue(
            pd.api.types.is_datetime64_any_dtype(df["created_at"])
        )

    def test_empty_analytics_data(self):
        df = prepare_analytics_dataframe([])

        self.assertTrue(df.empty)

    def test_incident_trends(self):
        df = prepare_analytics_dataframe(SAMPLE_REPORTS)
        trends = get_incident_trends(df)

        self.assertFalse(trends.empty)
        self.assertIn("incidents", trends.columns)

    def test_top_locations(self):
        df = prepare_analytics_dataframe(SAMPLE_REPORTS)
        result = get_top_locations(df)

        self.assertEqual(result.iloc[0]["location"], "Cairo")
        self.assertEqual(result.iloc[0]["incidents"], 2)

    def test_top_categories(self):
        df = prepare_analytics_dataframe(SAMPLE_REPORTS)
        result = get_top_categories(df)

        self.assertEqual(result.iloc[0]["category"], "Water")

    def test_priority_distribution(self):
        df = prepare_analytics_dataframe(SAMPLE_REPORTS)
        result = get_priority_distribution(df)

        self.assertEqual(result["incidents"].sum(), 3)

    def test_spike_detection(self):
        df = prepare_analytics_dataframe(SAMPLE_REPORTS)
        result = detect_incident_spikes(df)

        self.assertIn("is_spike", result.columns)

    def test_smart_alerts(self):
        alerts = generate_smart_alerts(SAMPLE_REPORTS)

        self.assertTrue(
            any(alert["type"] == "High Priority" for alert in alerts)
        )

    def test_advanced_search(self):
        result = filter_reports(
            SAMPLE_REPORTS,
            category="Water",
            priority="Normal",
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["id"], 3)

    def test_report_dataframe(self):
        df = prepare_report_dataframe(SAMPLE_REPORTS)

        self.assertEqual(len(df), 3)
        self.assertIn("description", df.columns)

    def test_csv_export(self):
        df = prepare_report_dataframe(SAMPLE_REPORTS)
        csv_data = export_to_csv(df)

        self.assertIsInstance(csv_data, bytes)
        self.assertIn(b"description", csv_data)

    def test_pdf_export(self):
        df = prepare_report_dataframe(SAMPLE_REPORTS)
        pdf_data = export_to_pdf(df)

        self.assertIsInstance(pdf_data, bytes)
        self.assertTrue(pdf_data.startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
