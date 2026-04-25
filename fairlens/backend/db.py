import sqlite3
import json
import uuid
import os
import numpy as np

class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, (np.bool_, bool)):
            return bool(obj)
        return super(NpEncoder, self).default(obj)

DB_FILE = os.path.join(os.path.dirname(__file__), "fairlens.db")

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                prediction_col TEXT,
                label_col TEXT,
                protected_cols TEXT,
                dataset_path TEXT
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS audits (
                session_id TEXT PRIMARY KEY,
                audit_json TEXT
            )
        ''')
        conn.commit()

init_db()

def create_session(dataset_path: str) -> str:
    session_id = str(uuid.uuid4())
    with get_db() as conn:
        conn.execute(
            "INSERT INTO sessions (session_id, dataset_path) VALUES (?, ?)", 
            (session_id, dataset_path)
        )
        conn.commit()
    return session_id

def get_session(session_id: str) -> dict:
    with get_db() as conn:
        cur = conn.execute("SELECT * FROM sessions WHERE session_id=?", (session_id,))
        row = cur.fetchone()
        if row:
            res = dict(row)
            if res.get("protected_cols"):
                res["protected_cols"] = json.loads(res["protected_cols"])
            return res
    return None

def save_config(session_id: str, prediction_col: str, label_col: str, protected_cols: list):
    with get_db() as conn:
        conn.execute(
            "UPDATE sessions SET prediction_col=?, label_col=?, protected_cols=? WHERE session_id=?",
            (prediction_col, label_col, json.dumps(protected_cols, cls=NpEncoder), session_id)
        )
        conn.commit()

def save_audit(session_id: str, audit_data: dict):
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO audits (session_id, audit_json) VALUES (?, ?)",
            (session_id, json.dumps(audit_data, cls=NpEncoder))
        )
        conn.commit()

def load_audit(session_id: str) -> dict:
    with get_db() as conn:
        cur = conn.execute("SELECT audit_json FROM audits WHERE session_id=?", (session_id,))
        row = cur.fetchone()
        if row:
            return json.loads(row["audit_json"])
    return None

def delete_session(session_id: str):
    with get_db() as conn:
        conn.execute("DELETE FROM sessions WHERE session_id=?", (session_id,))
        conn.execute("DELETE FROM audits WHERE session_id=?", (session_id,))
        conn.commit()
