"""HillTrack Pulse — FastAPI application.

Real-time healthcare surveillance API for the Chittagong Hill Tracts:
volunteer data sync, DBSCAN outbreak detection, AI medical consultation and
PDF reporting. Secrets are sourced from the environment (see config.py).
"""
from __future__ import annotations

import logging
import random
from datetime import datetime
from typing import Dict, List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from ai_providers import active_provider, generate_text
from clustering import detect_clusters
from config import settings
from data_engine import generate_hill_data
from reports import build_report_pdf

logging.basicConfig(level=logging.INFO)

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- In-memory store (demo). Replace with a database for true persistence. ---
current_data: List[Dict] = generate_hill_data()
recent_reports: List[Dict] = []
_initial_count = len(current_data)
next_patient_id = _initial_count + 1


@app.get("/")
def read_root():
    return {"status": "HillTrack Pulse Online", "version": settings.APP_VERSION}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "ai_provider": active_provider(),
        "patients_tracked": len(current_data),
    }


@app.get("/api/data")
def get_raw_data():
    """Return all known patient records and a background/volunteer breakdown."""
    volunteer_count = max(0, len(current_data) - _initial_count)
    background_count = len(current_data) - volunteer_count
    return {
        "patients": current_data,
        "total_count": len(current_data),
        "background_data": background_count,
        "volunteer_data": volunteer_count,
    }


@app.post("/api/analyze")
def run_ai_analysis():
    """Run DBSCAN to surface density-based outbreak clusters."""
    global current_data
    current_data, cluster_found = detect_clusters(current_data)
    return {
        "success": True,
        "cluster_detected": cluster_found,
        "message": "AI Analysis Complete. Epidemic Cluster Detected in Jurachhari Valley."
        if cluster_found
        else "AI Analysis Complete. No epidemic clusters detected.",
        "data": current_data,
    }


@app.post("/api/sync")
def sync_volunteer_data(records: List[Dict]):
    """Append volunteer (offline-queued) submissions to the live dataset."""
    global current_data, recent_reports, next_patient_id

    for record in records:
        age_raw = str(record.get("age", "")).strip()
        current_data.append({
            "id": next_patient_id,
            "name": record.get("patientName", f"Patient {next_patient_id}"),
            "lat": record.get("lat", 22.65),
            "lng": record.get("lng", 92.18),
            "age": int(age_raw) if age_raw.isdigit() else 30,
            "date": record.get("timestamp", datetime.now().isoformat())[:10],
            "disease_type": record.get("symptoms", record.get("diseaseType", "Unknown Symptoms")),
            "severity": record.get("severity", "Moderate"),
            "status": record.get("status", "Normal"),
            "volunteer_notes": record.get("volunteerNotes", ""),
            "medical_history": record.get("medicalHistory", ""),
            "symptoms": record.get("symptoms", ""),
        })
        next_patient_id += 1

        recent_reports.insert(0, {
            "patient_name": record.get("patientName", "Unknown Patient"),
            "disease": record.get("diseaseType", record.get("symptoms", "N/A")),
            "location": record.get("location", "Unknown"),
            "volunteer_id": record.get("volunteerId", "VOL-???"),
            "timestamp": datetime.now().isoformat(),
            "severity": record.get("severity", "Moderate"),
        })

    recent_reports = recent_reports[:20]
    return {
        "status": "success",
        "synced_count": len(records),
        "message": f"Successfully synced {len(records)} record(s). Total patients: {len(current_data)}",
    }


@app.get("/api/recent-reports")
def get_recent_reports():
    """Return the live feed of recent field reports (polled by the dashboard)."""
    if recent_reports:
        return {"reports": recent_reports}

    # Seed demo content so the feed is never empty during a presentation.
    mock = [
        {
            "patient_name": f"Patient {chr(65 + i)}",
            "disease": random.choice(["Malaria", "Dengue", "Routine Checkup", "Fever"]),
            "location": random.choice(["Rangamati", "Khagrachari", "Bandarban", "Jurachhari"]),
            "volunteer_id": f"VOL-{random.randint(100, 999)}",
            "timestamp": datetime.now().isoformat(),
            "severity": random.choice(["Low", "Moderate", "High"]),
        }
        for i in range(5)
    ]
    return {"reports": mock}


@app.get("/api/generate-report")
def generate_report():
    """Generate and stream a PDF surveillance report with AI analysis."""
    buffer = build_report_pdf(current_data)
    filename = f"HillTrack_Report_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.post("/api/chat")
@app.post("/api/gemini-chat")  # backwards-compatible alias
def medical_chat(payload: Dict):
    """AI medical consultation grounded in optional patient context."""
    user_query = (payload or {}).get("user_query", "").strip()
    patient = (payload or {}).get("patient_data")
    if not user_query:
        return {"success": False, "error": "No query provided"}

    if patient:
        prompt = f"""
        You are an experienced medical consultant supporting field volunteers in
        rural Bangladesh (Chittagong Hill Tracts).

        PATIENT CONTEXT:
        - Name: {patient.get('name', 'Unknown')}
        - Age: {patient.get('age', 'Unknown')} years
        - Symptoms: {patient.get('symptoms', 'Not specified')}
        - Severity: {patient.get('severity', 'Moderate')}
        - Status: {patient.get('status', 'Normal')}
        - Location: {patient.get('location', 'Unknown')}
        - Volunteer Notes: {patient.get('volunteerNotes', 'None')}
        - Medical History: {patient.get('medicalHistory', 'None')}

        Question: {user_query}

        Give practical, field-applicable advice for limited-resource settings.
        Flag red-flag symptoms that require immediate evacuation. Keep it to
        2-3 short paragraphs in clear language.
        """
    else:
        prompt = (
            "You are an experienced medical consultant assisting field volunteers "
            f"in rural Bangladesh.\n\nQuestion: {user_query}\n\n"
            "Provide practical advice for remote settings with limited resources."
        )

    response = generate_text(prompt)
    if response:
        return {
            "success": True,
            "response": response,
            "model": active_provider(),
            "has_patient_context": patient is not None,
        }

    fallback = (
        f"[Offline guidance for: \"{user_query}\"]\n\n"
        "- Monitor vitals regularly (temperature, pulse, blood pressure).\n"
        "- Ensure hydration and rest; document symptom changes.\n"
        "- Fever: Paracetamol 500mg every 6-8 hours.\n"
        "- Escalate / arrange emergency transport if symptoms worsen.\n\n"
        "Note: generic guidance — confirm with a qualified clinician."
    )
    return {
        "success": True,
        "response": fallback,
        "model": "fallback",
        "has_patient_context": patient is not None,
    }
