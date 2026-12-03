import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("tracker.db")

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS players ("
    player_id INTEGER PRIMARY KEY, 
    name TEXT NOT NULL)
""")

cursor.execute("""CREATE TABLE IF NOT EXISTS ratings (
    rating_id INTEGER PRIMARY KEY,
    player_id INTEGER NOT NULL,
    rating_date DATE NOT NULL,
    rating_type TEXT NOT NULL,
    value REAL NOT NULL CHECK(value > 0),

    FOREIGN KEY (player_id)
        REFERENCES players(player_id)
        ON DELETE CASCADE,

    UNIQUE(player_id, rating_date, rating_type))
""")

# Inserting sample players and ratings
cursor.executemany("""INSERT OR IGNORE INTO players 
(player_id, name)
VALUES (?, ?)
""", [
    (1, "Lily Wang"),
    (2, "Kiera Chen"),
    (3, "Nysa Chetia")
])

cursor.executemany("""INSERT OR IGNORE INTO ratings
(player_id, rating_date, rating_type, value)
VALUES (?, ?, ?, ?)
""", [
    (1, "2026-01-10", "singles", 7.20),
    (1, "2026-03-10", "singles", 7.30),
    (1, "2026-05-10", "singles", 7.50),

    (2, "2026-01-10", "singles", 5.50),
    (2, "2026-03-10", "singles", 5.40),
    (2, "2026-05-10", "singles", 5.80),

    (3, "2026-01-10", "singles", 7.60),
    (3, "2026-03-10", "singles", 7.60),
    (3, "2026-05-10", "singles", 7.75)
])

conn.commit()

print("Database created")

conn.close()