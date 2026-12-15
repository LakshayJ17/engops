# Database connections and schema

import sqlite3

DB_PATH = "data/engops.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database():
    conn = get_connection()

    conn.execute("""
CREATE TABLE IF NOT EXISTS team_members(
id INTEGER PRIMARY KEY,
name TEXT NOT NULL,
username TEXT NOT NULL UNIQUE,
password_hash TEXT NOT NULL,
role TEXT NOT NULL,
department TEXT NOT NULL,
access_role TEXT NOT NULL DEFAULT 'developer'
CHECK(access_role in ('developer', 'admin'))
)
    """)

    conn.execute("""
CREATE TABLE IF NOT EXISTS tickets(
id INTEGER PRIMARY KEY,
title TEXT NOT NULL,
description TEXT NOT NULL,
priority TEXT NOT NULL DEFAULT 'Medium' CHECK(priority IN ('Low', 'Medium', 'High', 'Critical')),
status TEXT NOT NULL DEFAULT 'Open' CHECK(status in ('Open', 'In Progress', 'Resolved')),
department TEXT NOT NULL,
assigned_to INTEGER,
created_at TEXT DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (assigned_to) REFERENCES team_members(id)
)
""")

    conn.execute("""
CREATE TABLE IF NOT EXISTS approval_requests (
id INTEGER PRIMARY KEY,
requested_by INTEGER NOT NULL,
tool_name TEXT NOT NULL,
tool_args TEXT NOT NULL,
status TEXT NOT NULL DEFAULT 'Pending' CHECK(status in ('Pending','Approved','Rejected')),
reviewed_by INTEGER,
created_at TEXT DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (requested_by) REFERENCES team_members(id),
FOREIGN KEY (reviewed_by) REFERENCES team_members(id)

)
""")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    initialize_database()
    print("DB initialized successfully")