
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path("data/athar.db")


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")

    return con


def init_db():
    with connect() as con:

        con.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL DEFAULT 'manual',
                external_id TEXT UNIQUE,
                created_at TEXT,
                description TEXT NOT NULL,
                category TEXT,
                location TEXT,
                language TEXT,
                priority TEXT NOT NULL DEFAULT 'Normal',
                status TEXT NOT NULL DEFAULT 'New',
                related_to INTEGER,
                inserted_at TEXT NOT NULL,
                latitude REAL,
                longitude REAL
            )
        """)

        columns = {
            row["name"]
            for row in con.execute(
                "PRAGMA table_info(reports)"
            ).fetchall()
        }

        if "latitude" not in columns:
            con.execute(
                "ALTER TABLE reports ADD COLUMN latitude REAL"
            )

        if "longitude" not in columns:
            con.execute(
                "ALTER TABLE reports ADD COLUMN longitude REAL"
            )

        # Duplicate review table
        con.execute("""
            CREATE TABLE IF NOT EXISTS duplicate_reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                report_a_id INTEGER NOT NULL,
                report_b_id INTEGER NOT NULL,

                decision TEXT NOT NULL CHECK (
                    decision IN (
                        'Confirmed Duplicate',
                        'Not Duplicate'
                    )
                ),

                notes TEXT,

                reviewed_at TEXT NOT NULL,

                UNIQUE(report_a_id, report_b_id),

                CHECK(report_a_id < report_b_id),

                FOREIGN KEY(report_a_id)
                    REFERENCES reports(id),

                FOREIGN KEY(report_b_id)
                    REFERENCES reports(id)
            )
        """)

        con.commit()


def save_reports(records):
    inserted = 0

    with connect() as con:

        for r in records:

            try:
                con.execute("""
                    INSERT OR IGNORE INTO reports (
                        source,
                        external_id,
                        created_at,
                        description,
                        category,
                        location,
                        language,
                        priority,
                        status,
                        related_to,
                        inserted_at,
                        latitude,
                        longitude
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    r.get("source", "manual"),
                    r.get("external_id"),
                    r.get("created_at"),
                    r.get("description") or "No description",
                    r.get("category"),
                    r.get("location"),
                    r.get("language", "Unknown"),
                    r.get("priority", "Normal"),
                    r.get("status", "New"),
                    r.get("related_to"),
                    datetime.now(timezone.utc).isoformat(),
                    r.get("latitude"),
                    r.get("longitude")
                ))

                inserted += con.execute(
                    "SELECT changes()"
                ).fetchone()[0]

            except sqlite3.IntegrityError:
                pass

            if r.get("external_id"):
                con.execute("""
                    UPDATE reports
                    SET
                        latitude = COALESCE(latitude, ?),
                        longitude = COALESCE(longitude, ?)
                    WHERE external_id = ?
                """, (
                    r.get("latitude"),
                    r.get("longitude"),
                    r.get("external_id")
                ))

        con.commit()

    return inserted


def get_reports():
    with connect() as con:

        rows = con.execute("""
            SELECT *
            FROM reports
            ORDER BY created_at DESC
            LIMIT 1000
        """).fetchall()

    return [dict(row) for row in rows]


def report_count():
    with connect() as con:

        return con.execute(
            "SELECT COUNT(*) FROM reports"
        ).fetchone()[0]


# =====================================
# DUPLICATE REVIEW FUNCTIONS
# =====================================

def save_duplicate_review(
    report_a_id,
    report_b_id,
    decision,
    notes=None
):
    allowed_decisions = [
        "Confirmed Duplicate",
        "Not Duplicate"
    ]

    if decision not in allowed_decisions:
        raise ValueError("Invalid duplicate review decision.")

    report_a_id = int(report_a_id)
    report_b_id = int(report_b_id)

    if report_a_id == report_b_id:
        raise ValueError("A report cannot be compared with itself.")

    # Keep report IDs in a consistent order
    report_a_id, report_b_id = sorted(
        [report_a_id, report_b_id]
    )

    reviewed_at = datetime.now(
        timezone.utc
    ).isoformat()

    with connect() as con:

        con.execute("""
            INSERT INTO duplicate_reviews (
                report_a_id,
                report_b_id,
                decision,
                notes,
                reviewed_at
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(report_a_id, report_b_id)
            DO UPDATE SET
                decision = excluded.decision,
                notes = excluded.notes,
                reviewed_at = excluded.reviewed_at
        """, (
            report_a_id,
            report_b_id,
            decision,
            notes,
            reviewed_at
        ))

        con.commit()


def get_duplicate_review(report_a_id, report_b_id):

    report_a_id, report_b_id = sorted([
        int(report_a_id),
        int(report_b_id)
    ])

    with connect() as con:

        row = con.execute("""
            SELECT *
            FROM duplicate_reviews
            WHERE report_a_id = ?
              AND report_b_id = ?
        """, (
            report_a_id,
            report_b_id
        )).fetchone()

    return dict(row) if row else None


def get_duplicate_reviews():

    with connect() as con:

        rows = con.execute("""
            SELECT *
            FROM duplicate_reviews
            ORDER BY reviewed_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


def duplicate_review_count():

    with connect() as con:

        return con.execute("""
            SELECT COUNT(*)
            FROM duplicate_reviews
        """).fetchone()[0]
