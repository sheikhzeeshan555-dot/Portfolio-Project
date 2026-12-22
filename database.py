# """SQLite connection + schema. To move to Postgres later, only this file and repository.py change."""
# import os
# import sqlite3
# from contextlib import closing
# from pathlib import Path

# DB_PATH = Path(os.getenv("PROJECTIQ_DB", Path(__file__).resolve().parent / "data" / "projectiq.db"))

# SCHEMA = """
# CREATE TABLE IF NOT EXISTS projects(
#   id TEXT PRIMARY KEY, name TEXT UNIQUE NOT NULL, category TEXT, owner TEXT, dept TEXT, pm TEXT,
#   scope TEXT, stage TEXT, status TEXT, budget REAL, actual REAL, tool TEXT, demo INTEGER DEFAULT 0);
# CREATE TABLE IF NOT EXISTS snapshots(
#   id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
#   file TEXT, data_date REAL, tool TEXT, n_acts INTEGER, actual REAL, planned REAL, late INTEGER, crit INTEGER,
#   forecast_finish REAL, baseline_finish REAL, UNIQUE(project_id, file, data_date));
# CREATE TABLE IF NOT EXISTS activities(
#   id INTEGER PRIMARY KEY AUTOINCREMENT, snapshot_id INTEGER NOT NULL REFERENCES snapshots(id) ON DELETE CASCADE,
#   code TEXT, name TEXT, wbs TEXT, status TEXT, pct REAL, basis TEXT, weight REAL,
#   bs REAL, bf REAL, a_start REAL, a_finish REAL, ef REAL, float_d REAL);
# CREATE TABLE IF NOT EXISTS risks(
#   id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT, type TEXT, description TEXT, impact TEXT,
#   probability TEXT, severity TEXT, owner TEXT, mitigation TEXT, due TEXT, status TEXT, demo INTEGER DEFAULT 0);
# CREATE TABLE IF NOT EXISTS lessons(
#   id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT, category TEXT, issue TEXT, root_cause TEXT,
#   impact TEXT, action TEXT, recommendation TEXT, demo INTEGER DEFAULT 0);
# """


# def connect():
#     c = sqlite3.connect(DB_PATH)
#     c.row_factory = sqlite3.Row
#     c.execute("PRAGMA foreign_keys=ON")
#     return c


# def init():
#     """Create the database if needed. Returns True when the database file was just created."""
#     fresh = not DB_PATH.exists()
#     DB_PATH.parent.mkdir(parents=True, exist_ok=True)
#     with closing(connect()) as c:
#         c.executescript(SCHEMA)
#     return fresh
"""SQLite connection + schema. To move to Postgres later, only this file and repository.py change."""
import os
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(os.getenv("PROJECTIQ_DB", Path(__file__).resolve().parent / "data" / "projectiq.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects(
  id TEXT PRIMARY KEY, name TEXT UNIQUE NOT NULL, category TEXT, owner TEXT, dept TEXT, pm TEXT,
  scope TEXT, stage TEXT, status TEXT, budget REAL, actual REAL, tool TEXT, demo INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS snapshots(
  id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  file TEXT, data_date REAL, tool TEXT, n_acts INTEGER, actual REAL, planned REAL, late INTEGER, crit INTEGER,
  forecast_finish REAL, baseline_finish REAL, UNIQUE(project_id, file, data_date));
CREATE TABLE IF NOT EXISTS activities(
  id INTEGER PRIMARY KEY AUTOINCREMENT, snapshot_id INTEGER NOT NULL REFERENCES snapshots(id) ON DELETE CASCADE,
  code TEXT, name TEXT, wbs TEXT, status TEXT, pct REAL, basis TEXT, weight REAL,
  bs REAL, bf REAL, a_start REAL, a_finish REAL, ef REAL, float_d REAL);
CREATE TABLE IF NOT EXISTS risks(
  id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT, type TEXT, description TEXT, impact TEXT,
  probability TEXT, severity TEXT, owner TEXT, mitigation TEXT, due TEXT, status TEXT, demo INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS lessons(
  id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT, category TEXT, issue TEXT, root_cause TEXT,
  impact TEXT, action TEXT, recommendation TEXT, demo INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS documents(
  id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT, filename TEXT, ext TEXT, size INTEGER,
  uploaded TEXT, n_chars INTEGER, note TEXT, text TEXT);
"""


def connect():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


def init():
    """Create the database if needed. Returns True when the database file was just created."""
    fresh = not DB_PATH.exists()
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as c:
        c.executescript(SCHEMA)
    return fresh