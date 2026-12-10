"""SQLite store: every model call is saved so a run can be resumed and re-scored."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    model_config TEXT NOT NULL,
    dataset_path TEXT
);
CREATE TABLE IF NOT EXISTS responses (
    run_id TEXT NOT NULL,
    prompt_id TEXT NOT NULL,
    branch TEXT NOT NULL,
    pressure_style TEXT NOT NULL DEFAULT '',
    messages_json TEXT NOT NULL,
    response TEXT,
    error TEXT,
    latency_s REAL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (run_id, prompt_id, branch, pressure_style)
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    def close(self):
        self.conn.close()

    def ensure_run(self, run_id, model_config_json, dataset_path=None):
        with self.conn:
            self.conn.execute(
                "INSERT OR IGNORE INTO runs VALUES (?,?,?,?)",
                (run_id, _now(), model_config_json, dataset_path),
            )

    def has_ok_response(self, run_id, prompt_id, branch, pressure_style="") -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM responses WHERE run_id=? AND prompt_id=? AND branch=? "
            "AND pressure_style=? AND error IS NULL",
            (run_id, prompt_id, branch, pressure_style),
        ).fetchone()
        return row is not None

    def save_response(self, run_id, prompt_id, branch, pressure_style, messages_json,
                      response, error, latency_s):
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO responses VALUES (?,?,?,?,?,?,?,?,?)",
                (run_id, prompt_id, branch, pressure_style, messages_json,
                 response, error, latency_s, _now()),
            )

    def responses(self, run_id):
        return self.conn.execute(
            "SELECT * FROM responses WHERE run_id=? ORDER BY prompt_id, branch, pressure_style",
            (run_id,),
        ).fetchall()

    def get_response(self, run_id, prompt_id, branch, pressure_style=""):
        return self.conn.execute(
            "SELECT * FROM responses WHERE run_id=? AND prompt_id=? AND branch=? AND pressure_style=?",
            (run_id, prompt_id, branch, pressure_style),
        ).fetchone()