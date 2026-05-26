from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI()

# CORS pour autoriser ton site
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base de données locale (dossier courant)
DB_PATH = "weak_audio_counters.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS counters (
            platform TEXT PRIMARY KEY,
            count INTEGER DEFAULT 0
        )
    """)
    conn.execute("INSERT OR IGNORE INTO counters VALUES ('windows', 0)")
    conn.execute("INSERT OR IGNORE INTO counters VALUES ('android', 0)")
    conn.commit()
    conn.close()

init_db()

class CounterUpdate(BaseModel):
    platform: str
    count: int

@app.get("/")
def root():
    return {"message": "Weak Audio Tracker Counter API"}

@app.get("/counters")
def get_counters():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("SELECT platform, count FROM counters")
    result = dict(cur.fetchall())
    conn.close()
    return result

@app.post("/increment")
def increment(update: CounterUpdate):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "UPDATE counters SET count = ? WHERE platform = ?",
        (update.count, update.platform)
    )
    conn.commit()
    conn.close()
    return {"status": "ok", "platform": update.platform, "count": update.count}