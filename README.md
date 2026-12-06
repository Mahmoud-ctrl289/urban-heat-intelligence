# Urban Heat Intelligence Dashboard

A full-stack project for collecting, storing, analyzing, and visualizing urban temperature readings using **Python (FastAPI)**, **SQLite**, **Angular**, **Chart.js**, and **FortyGuard API** integration.

## Project Structure

- `main.py`: FastAPI application with endpoints for health check (`GET /`), adding readings (`POST /temperatures`), listing readings (`GET /temperatures`), and syncing from FortyGuard (`POST /temperatures/fortyguard/{zone}`).
- `fortyguard_service.py`: Service module that reads `FORTYGUARD_API_KEY` and `FORTYGUARD_API_URL` from environment variables and fetches zone temperatures.
- `requirements.txt`: Python dependencies for the backend.
- `frontend/package.json`: Angular and `chart.js` configuration.
- `frontend/src/app/heat-dashboard.component.ts`: Standalone Angular component displaying summary metrics (`Readings`, `Average`, `Peak`), a form to add readings, a temperature bar chart, and the readings list.

## Running the Backend

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
export FORTYGUARD_API_KEY="your_api_key_here"
export FORTYGUARD_API_URL="[https://api.fortyguard.com/v1/temperature](https://api.fortyguard.com/v1/temperature)"
uvicorn main:app --reload
cd frontend
npm install
npm start
