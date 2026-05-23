"""One-time script to create the macro database schema and insert series metadata."""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import sqlite3
import config
from datetime import datetime


def create_tables(conn):
    """Create the series and observations tables."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS series (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            units TEXT,
            frequency TEXT,
            category TEXT,
            source TEXT DEFAULT 'FRED',
            source_id TEXT,
            notes TEXT
        )
    """)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS observations (
            series_id TEXT NOT NULL,
            date TEXT NOT NULL,
            value REAL NOT NULL,
            PRIMARY KEY (series_id, date),
            FOREIGN KEY (series_id) REFERENCES series(id)
        )
    """)
    
    conn.commit()
    print("Tables created.")


def insert_series(conn):
    """Insert series metadata. Safe to re-run (INSERT OR REPLACE)."""
    for s in config.FRED_SERIES:
        series_id, name, units, frequency, category = s
        conn.execute("""
            INSERT OR REPLACE INTO series (id, name, units, frequency, category, source, source_id)
            VALUES (?, ?, ?, ?, ?, 'FRED', ?)
        """, (series_id, name, units, frequency, category, series_id))
    
    conn.commit()
    print(f"Inserted {len(config.FRED_SERIES)} series.")


def main():
    conn = sqlite3.connect(config.DB_PATH)
    create_tables(conn)
    insert_series(conn)
    conn.close()
    print("Database initialised successfully.")


if __name__ == "__main__":
    main()
