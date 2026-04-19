#!/usr/bin/env bash
set -e

APP_DIR="$HOME/apps/minibank"
DB_FILE="$APP_DIR/bank.db"

echo "==> Initializing database"

cd "$APP_DIR"

python3 <<EOF
import sqlite3

db = sqlite3.connect("$DB_FILE")
c = db.cursor()

# Create users table
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password TEXT,
    balance REAL
)
""")

# Create transactions table
c.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY,
    sender_id INTEGER,
    receiver_id INTEGER,
    amount REAL,
    created_at TEXT
)
""")

users = [
    ("alice", "alice", 1000),
    ("bob", "bob", 1000),
    ("carol", "carol", 1000),
    ("dave", "dave", 1000),
]

for u in users:
    try:
        c.execute(
            "INSERT INTO users (username, password, balance) VALUES (?, ?, ?)",
            u,
        )
    except sqlite3.IntegrityError:
        pass

db.commit()
db.close()

print("Database initialized successfully")
EOF