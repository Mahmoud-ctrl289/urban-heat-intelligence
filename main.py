from fastapi import FastAPI

app = FastAPI(title="Urban Heat Intelligence API")


@app.get("/")
def home():
    return {
        "status": "running",
        "project": "Urban Heat Intelligence Dashboard",
        "message": "Backend is ready from mobile!"
    }
