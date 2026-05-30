import datetime
import sqlite3
from typing import Dict, List, Optional

import pandas as pd

from rental_dashboard.config import DB_PATH


def init_db(db_path: str = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS listings (
            id          TEXT PRIMARY KEY,
            zip_code    TEXT,
            address     TEXT,
            city        TEXT,
            beds        INTEGER,
            baths       REAL,
            sqft        INTEGER,
            rent        REAL,
            price_sqft  REAL,
            days_listed INTEGER,
            deal_score  TEXT,
            deal_pct    REAL,
            snapshot_ts TEXT
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS snapshots (
            zip_code    TEXT,
            snapshot_ts TEXT,
            median_rent REAL,
            avg_sqft    REAL,
            listing_cnt INTEGER,
            brief       TEXT,
            PRIMARY KEY (zip_code, snapshot_ts)
        )
        """
    )

    conn.commit()
    conn.close()


def save_snapshot(
    zip_code: str,
    listings: List[Dict],
    brief: str,
    metrics: Dict,
    db_path: str = DB_PATH,
) -> str:
    snapshot_ts = datetime.datetime.utcnow().isoformat()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    for listing in listings:
        cursor.execute(
            """
            INSERT OR REPLACE INTO listings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                listing["id"],
                zip_code,
                listing.get("formattedAddress", ""),
                listing.get("city", ""),
                listing.get("bedrooms", 0),
                listing.get("bathrooms", 0),
                listing.get("squareFootage", 0),
                listing.get("price", 0),
                listing.get("price_sqft", 0),
                listing.get("daysOnMarket", 0),
                listing.get("deal_score", "Unknown"),
                listing.get("deal_pct", 0),
                snapshot_ts,
            ),
        )

    cursor.execute(
        """
        INSERT OR REPLACE INTO snapshots VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            zip_code,
            snapshot_ts,
            metrics["median_rent"],
            metrics["avg_sqft"],
            metrics["listing_count"],
            brief,
        ),
    )

    conn.commit()
    conn.close()
    return snapshot_ts


def load_prior_snapshot(zip_code: str, db_path: str = DB_PATH) -> Optional[pd.DataFrame]:
    conn = sqlite3.connect(db_path)

    try:
        df = pd.read_sql_query(
            """
            SELECT *
            FROM snapshots
            WHERE zip_code = ?
            ORDER BY snapshot_ts DESC
            LIMIT 5
            """,
            conn,
            params=(zip_code,),
        )
        return df if not df.empty else None
    except Exception:
        return None
    finally:
        conn.close()
