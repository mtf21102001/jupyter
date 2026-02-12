import sqlite3
import os
import json

DB_NAME = "hotel_automation.db"


def init_db():
    if os.path.exists(DB_NAME):
        print(f"Database {DB_NAME} finding... Resetting content.")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Drop old tables to ensure fresh start
    cursor.execute("DROP TABLE IF EXISTS availability")
    cursor.execute("DROP TABLE IF EXISTS snapshots")
    cursor.execute("DROP TABLE IF EXISTS hotels")

    # 1. Hotels Table
    cursor.execute("""
    CREATE TABLE hotels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        format_type TEXT NOT NULL,
        config_json TEXT 
    )
    """)

    # 2. Snapshots Table
    cursor.execute("""
    CREATE TABLE snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hotel_id INTEGER NOT NULL,
        checkin_date TEXT, 
        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        original_filename TEXT,
        json_data TEXT, 
        html_preview TEXT,
        FOREIGN KEY (hotel_id) REFERENCES hotels (id)
    )
    """)

    # 3. Availability Table
    cursor.execute("""
    CREATE TABLE availability (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        snapshot_id INTEGER NOT NULL,
        room_type TEXT NOT NULL,
        date TEXT NOT NULL, 
        status TEXT NOT NULL, 
        raw_value TEXT,
        FOREIGN KEY (snapshot_id) REFERENCES snapshots (id)
    )
    """)

    # Seed Data
    hotels_to_seed = [
        (
            "Traders Hotel Kuala Lumpur",
            "PDF_COLOR_GRID",
            json.dumps(
                {
                    "parser": "pdf_grid",
                    "color_map": {
                        "#ff0000": "CLOSED",
                        "#000000": "CLOSED",
                        "R": "ON_REQUEST",
                        "default": "OPEN",
                    },
                }
            ),
        ),
        (
            "Shangri-La Golden Sands",
            "PDF_SHANGRI_LA",
            json.dumps(
                {
                    "parser": "pdf_shangri_la",
                    "color_map": {"X": "CLOSED", "default": "OPEN"},
                }
            ),
        ),
        (
            "Shangri-La Rasa Sayang",
            "PDF_SHANGRI_LA",
            json.dumps(
                {
                    "parser": "pdf_shangri_la",
                    "color_map": {"X": "CLOSED", "default": "OPEN"},
                }
            ),
        ),
    ]

    for name, ftype, config in hotels_to_seed:
        try:
            cursor.execute(
                "INSERT INTO hotels (name, format_type, config_json) VALUES (?, ?, ?)",
                (name, ftype, config),
            )
            print(f"Seeded '{name}'.")
        except sqlite3.IntegrityError:
            print(f"'{name}' already exists.")

    conn.commit()
    conn.close()
    print(f"Database {DB_NAME} reset and initialized successfully.")


if __name__ == "__main__":
    init_db()
