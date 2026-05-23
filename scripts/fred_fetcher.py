"""
FRED Data Fetcher
Pulls economic series from FRED and saves to macro.db.
Checks latest date per series and only adds new rows — safe to run repeatedly.
Always reimports last REIMPORT_DAYS to catch any data revisions.

Usage:
    python3 scripts/fred_fetcher.py           # fetches all series
    python3 scripts/fred_fetcher.py DGS10     # fetches a single series
"""

import pandas as pd
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import sqlite3
import config
from datetime import datetime, timedelta
from fredapi import Fred


def get_fred_client():
    """Create a FRED API client."""
    if config.FRED_API_KEY == "YOUR_API_KEY_HERE":
        raise ValueError(
            "Please set your FRED_API_KEY in config.py.\n"
            "Get one at: https://fred.stlouisfed.org/docs/api/api_key.html"
        )
    return Fred(api_key=config.FRED_API_KEY)


def get_latest_date(conn, series_id):
    """Get the most recent date in observations for a series."""
    row = conn.execute(
        "SELECT MAX(date) FROM observations WHERE series_id = ?",
        (series_id,)
    ).fetchone()
    return row[0] if row[0] else None


def fetch_series(fred, series_id):
    """
    Fetch a single series from FRED.
    Returns a pandas Series with date index and values.
    """
    try:
        data = fred.get_series(series_id)
        if data.empty:
            print(f"  WARNING: No data returned for {series_id}")
            return None
        return data
    except Exception as e:
        print(f"  ERROR fetching {series_id}: {e}")
        return None


def save_observations(conn, series_id, data):
    """Save observations to database. Uses INSERT OR REPLACE to handle updates."""
    saved = 0
    for date, value in data.items():
        if pd.isna(value):
            continue
        date_str = date.strftime('%Y-%m-%d') if hasattr(date, 'strftime') else str(date)[:10]
        try:
            conn.execute(
                "INSERT OR REPLACE INTO observations (series_id, date, value) VALUES (?, ?, ?)",
                (series_id, date_str, float(value))
            )
            saved += 1
        except Exception as e:
            print(f"  ERROR saving {series_id} {date_str}: {e}")
    
    conn.commit()
    return saved


def process_series(conn, fred, series_id, name):
    """
    Check latest date in DB, fetch only what's missing.
    Always reimports the last REIMPORT_DAYS to catch revisions.
    """
    print(f"── {name} ({series_id})")
    
    latest_date = get_latest_date(conn, series_id)
    
    # Calculate reimport date (for catching revisions)
    reimport_from = (datetime.today() - timedelta(days=config.REIMPORT_DAYS)).strftime("%Y-%m-%d")
    
    # Fetch all data from FRED
    data = fetch_series(fred, series_id)
    if data is None:
        return 0
    
    # Show what we got
    first_date = data.index[0]
    last_date = data.index[-1]
    print(f"  FRED has data from {first_date.strftime('%d %b %Y')} to {last_date.strftime('%d %b %Y')}")
    
    if latest_date:
        print(f"  Latest in DB: {latest_date}")
        # Filter to only new data + reimport window
        data = data[data.index >= (pd.Timestamp(reimport_from) - pd.Timedelta(days=1))]
        if data.empty:
            print(f"  No new data to save.")
            return 0
    else:
        print(f"  First import — saving all {len(data)} observations")
    
    saved = save_observations(conn, series_id, data)
    dates = [d.strftime('%Y-%m-%d') if hasattr(d, 'strftime') else str(d)[:10] 
             for d in [data.index[0], data.index[-1]]]
    print(f"  {saved} rows saved | {dates[0]} → {dates[1]}")
    return saved


def main():
    import pandas as pd  # Needed for pd.isna, pd.Timestamp
    
    # Determine which series to process
    if len(sys.argv) > 1:
        series_arg = sys.argv[1].upper()
        match = next((s for s in config.FRED_SERIES if s[0].upper() == series_arg), None)
        if match:
            series_to_run = [match]
        else:
            print(f"Series '{series_arg}' not found in config.FRED_SERIES")
            return
    else:
        series_to_run = config.FRED_SERIES
    
    print(f"FRED Data Fetcher")
    print(f"Processing {len(series_to_run)} series...\n")
    
    fred = get_fred_client()
    conn = sqlite3.connect(config.DB_PATH)
    
    total_saved = 0
    for s in series_to_run:
        series_id, name, units, frequency, category = s
        try:
            saved = process_series(conn, fred, series_id, name)
            total_saved += saved
        except Exception as e:
            print(f"  ERROR: {e}")
        print()
    
    # Update last_updated timestamps
    for s in series_to_run:
        series_id = s[0]
        conn.execute(
            "UPDATE series SET last_updated = ? WHERE id = ?",
            (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), series_id)
        )
    conn.commit()
    conn.close()
    
    print(f"Done. {total_saved} total new observations saved.")


if __name__ == "__main__":
    main()
