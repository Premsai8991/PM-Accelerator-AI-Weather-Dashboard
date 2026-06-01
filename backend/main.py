import json
import csv
import os
from datetime import datetime

from fastapi.responses import FileResponse
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from backend.database import Base, engine, get_db
from backend.models import WeatherRecord
from backend.weather_api import (
    get_coordinates,
    get_weather_data,
    create_weather_summary,
    is_coordinate_input
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PM Accelerator AI Weather Dashboard API",
    description="Full-stack weather application with frontend, backend, CRUD, API integration, and data export.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def resolve_location(location: str):
    coordinate_input = is_coordinate_input(location)

    if coordinate_input:
        latitude, longitude = coordinate_input
        return {
            "name": "Current Location",
            "country": "Detected by Browser",
            "latitude": latitude,
            "longitude": longitude
        }

    return get_coordinates(location)


@app.get("/")
def home():
    return {
        "message": "PM Accelerator AI Weather Dashboard API is running.",
        "developer": "Naga Prem Sai Nellure",
        "project": "Full-stack Weather App for AI Engineer Internship Technical Assessment"
    }


@app.get("/about")
def about():
    return {
        "developer": "Naga Prem Sai Nellure",
        "application": "PM Accelerator AI Weather Dashboard",
        "description": "This project is a full-stack weather dashboard built for the PM Accelerator AI Engineer Internship technical assessment.",
        "pm_accelerator": "Product Manager Accelerator supports future product managers, AI builders, and technology professionals through hands-on product development, mentorship, and real-world project experience."
    }


@app.post("/weather")
def create_weather_record(
    location: str,
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db)
):
    if not location.strip():
        raise HTTPException(status_code=400, detail="Location cannot be empty.")

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Dates must be in YYYY-MM-DD format.")

    if start > end:
        raise HTTPException(status_code=400, detail="Start date cannot be after end date.")

    try:
        coordinates = resolve_location(location)

        weather_data = get_weather_data(
            coordinates["latitude"],
            coordinates["longitude"],
            start_date,
            end_date
        )

        summary_data = create_weather_summary(weather_data)

        saved_location = f'{coordinates["name"]}, {coordinates["country"]}'

        record = WeatherRecord(
            location=saved_location,
            latitude=coordinates["latitude"],
            longitude=coordinates["longitude"],
            start_date=start_date,
            end_date=end_date,
            average_temperature=summary_data["average_temperature"],
            max_temperature=summary_data["max_temperature"],
            min_temperature=summary_data["min_temperature"],
            weather_summary=summary_data["summary"],
            raw_weather_data=json.dumps(weather_data)
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return {
            "message": "Weather record created successfully.",
            "record_id": record.id,
            "location": record.location,
            "latitude": record.latitude,
            "longitude": record.longitude,
            "start_date": record.start_date,
            "end_date": record.end_date,
            "average_temperature": record.average_temperature,
            "max_temperature": record.max_temperature,
            "min_temperature": record.min_temperature,
            "weather_summary": record.weather_summary,
            "google_maps_link": f"https://www.google.com/maps/search/?api=1&query={record.latitude},{record.longitude}",
            "weather_data": weather_data
        }

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/weather")
def get_all_weather_records(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).order_by(WeatherRecord.id.desc()).all()

    return {
        "total_records": len(records),
        "records": records
    }


@app.get("/weather/{record_id}")
def get_weather_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(WeatherRecord).filter(WeatherRecord.id == record_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Weather record not found.")

    return record


@app.put("/weather/{record_id}")
def update_weather_record(
    record_id: int,
    location: str,
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db)
):
    record = db.query(WeatherRecord).filter(WeatherRecord.id == record_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Weather record not found.")

    if not location.strip():
        raise HTTPException(status_code=400, detail="Location cannot be empty.")

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Dates must be in YYYY-MM-DD format.")

    if start > end:
        raise HTTPException(status_code=400, detail="Start date cannot be after end date.")

    try:
        coordinates = resolve_location(location)

        weather_data = get_weather_data(
            coordinates["latitude"],
            coordinates["longitude"],
            start_date,
            end_date
        )

        summary_data = create_weather_summary(weather_data)

        record.location = f'{coordinates["name"]}, {coordinates["country"]}'
        record.latitude = coordinates["latitude"]
        record.longitude = coordinates["longitude"]
        record.start_date = start_date
        record.end_date = end_date
        record.average_temperature = summary_data["average_temperature"]
        record.max_temperature = summary_data["max_temperature"]
        record.min_temperature = summary_data["min_temperature"]
        record.weather_summary = summary_data["summary"]
        record.raw_weather_data = json.dumps(weather_data)

        db.commit()
        db.refresh(record)

        return {
            "message": "Weather record updated successfully.",
            "record": record
        }

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.delete("/weather/{record_id}")
def delete_weather_record(record_id: int, db: Session = Depends(get_db)):
    record = db.query(WeatherRecord).filter(WeatherRecord.id == record_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Weather record not found.")

    db.delete(record)
    db.commit()

    return {
        "message": f"Weather record with ID {record_id} deleted successfully."
    }


@app.get("/export/json")
def export_json(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).all()

    data = []
    for record in records:
        data.append({
            "id": record.id,
            "location": record.location,
            "latitude": record.latitude,
            "longitude": record.longitude,
            "start_date": record.start_date,
            "end_date": record.end_date,
            "average_temperature": record.average_temperature,
            "max_temperature": record.max_temperature,
            "min_temperature": record.min_temperature,
            "weather_summary": record.weather_summary,
            "created_at": str(record.created_at)
        })

    os.makedirs("exports", exist_ok=True)
    file_path = "exports/weather_records.json"

    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)

    return {
        "message": "Weather records exported successfully as JSON.",
        "file_path": file_path,
        "records": data
    }


@app.get("/export/csv")
def export_csv(db: Session = Depends(get_db)):
    records = db.query(WeatherRecord).all()

    os.makedirs("exports", exist_ok=True)
    file_path = "exports/weather_records.csv"

    with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)

        writer.writerow([
            "id",
            "location",
            "latitude",
            "longitude",
            "start_date",
            "end_date",
            "average_temperature",
            "max_temperature",
            "min_temperature",
            "weather_summary",
            "created_at"
        ])

        for record in records:
            writer.writerow([
                record.id,
                record.location,
                record.latitude,
                record.longitude,
                record.start_date,
                record.end_date,
                record.average_temperature,
                record.max_temperature,
                record.min_temperature,
                record.weather_summary,
                record.created_at
            ])

    return {
        "message": "Weather records exported successfully as CSV.",
        "file_path": file_path,
        "total_records": len(records)
    }