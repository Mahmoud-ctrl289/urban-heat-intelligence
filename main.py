import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Urban Heat Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = "temperatures.db"


class TemperatureReading(BaseModel):
    zone: str
    temperature_c: float


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                zone TEXT NOT NULL,
                temperature_c REAL NOT NULL
            )
            """
        )
        conn.commit()


init_db()


@app.get("/")
def home():
    return {
        "status": "running",
        "project": "Urban Heat Intelligence Dashboard",
        "message": "Backend is ready with SQLite database!"
    }


@app.post("/temperatures")
def add_temperature(reading: TemperatureReading):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO readings (zone, temperature_c) VALUES (?, ?)",
            (reading.zone, reading.temperature_c)
        )
        conn.commit()
        new_id = cursor.lastrowid
    return {
        "message": "Temperature saved to database",
        "id": new_id,
        "data": reading
    }


@app.get("/temperatures")
def get_temperatures():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, zone, temperature_c FROM readings ORDER BY id DESC"
        ).fetchall()
    readings = [
        {"id": row[0], "zone": row[1], "temperature_c": row[2]}
        for row in rows
    ]
    return {
        "count": len(readings),
        "readings": readings
    }
