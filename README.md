# PM Accelerator AI Weather Dashboard

A full-stack weather forecast dashboard built for the PM Accelerator AI Engineer Internship Technical Assessment.

## Developer

Naga Prem Sai Nellure

## Project Overview

This project is a full-stack weather application that allows users to search for weather forecasts by location, view weather trends, save weather records, manage records with CRUD operations, export saved data, and use current browser location for weather lookup.

The application was built to satisfy both frontend and backend weather app assessment requirements.

## PM Accelerator Description

PM Accelerator supports aspiring product managers, AI builders, and technology professionals through hands-on product development, mentorship, and real-world project experience.

## Demo GIF

![Demo GIF](screenshots/demo.gif)

## Features

- Search weather by city or location
- Use current browser location
- Display weather forecast
- Show temperature trend chart
- Store weather search records in SQLite
- Full CRUD operations through FastAPI
- Export saved records as CSV and JSON
- Google Maps link for searched location
- Error handling for invalid inputs
- Responsive frontend dashboard

## Tech Stack

### Frontend
- HTML
- CSS
- JavaScript
- Chart.js

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Open-Meteo Weather API
- Open-Meteo Geocoding API

## Project Structure

```text
pm-accelerator-ai-weather-dashboard/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── weather_api.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── database/
├── exports/
├── screenshots/
├── requirements.txt
├── .gitignore
└── README.md
```

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/Premsai8991/PM-Accelerator-AI-Weather-Dashboard.git
cd PM-Accelerator-AI-Weather-Dashboard
```

### 2. Create and activate virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the backend server

```bash
uvicorn backend.main:app --reload
```

Backend will run at:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Open the frontend

Open this file in your browser:

```text
frontend/index.html
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API health check |
| GET | /about | Project and PM Accelerator information |
| POST | /weather | Create weather record |
| GET | /weather | Read all weather records |
| GET | /weather/{record_id} | Read one weather record |
| PUT | /weather/{record_id} | Update weather record |
| DELETE | /weather/{record_id} | Delete weather record |
| GET | /export/json | Export saved records as JSON |
| GET | /export/csv | Export saved records as CSV |

## Demo Video

Demo video link: https://drive.google.com/file/d/1MVi__RfiiYkiUXKjX_ni1rok840i-Cmi/view?usp=drive_link 


## Screenshots

### Dashboard Home
![Dashboard Home](screenshots/dashboard-home.png)

### Weather Forecast Result
![Weather Result](screenshots/weather-result.png)

### Current Location Feature
![Current Location](screenshots/current-location.png)

### Saved Weather Records
![Saved Records](screenshots/saved-records.png)

### Swagger API Documentation
![Swagger API](screenshots/swagger-api.png)

### Export CSV File
![Export CSV](screenshots/export-csv-file.png)

### Export JSON File
![Export JSON](screenshots/export-json-file.png)


## Notes

This project uses Open-Meteo APIs, so no API key is required.