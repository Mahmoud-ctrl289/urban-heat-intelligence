from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Urban Heat Intelligence API")


class TemperatureReading(BaseModel):
    zone: str
    temperature_c: float


temperature_logs: list[TemperatureReading] = []


@app.get("/")
def home():
    return {
        "status": "running",
        "project": "Urban Heat Intelligence Dashboard",
        "message": "Backend is ready from mobile!"
    }


@app.post("/temperatures")
def add_temperature(reading: TemperatureReading):
    temperature_logs.append(reading)
    return {
        "message": "Temperature recorded",
        "data": reading,
        "total_readings": len(temperature_logs)
    }


@app.get("/temperatures")
def get_temperatures():
    return {
        "count": len(temperature_logs),
        "readings": temperature_logs
    }

