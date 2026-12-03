"""Taller Genie por perfiles. App guía: FastAPI y un frontend estático sin paso de compilación."""

import json
import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

AQUI = Path(__file__).parent

app = FastAPI(title="Taller Genie por perfiles", version="1.0.0")

with open(AQUI / "data" / "tracks.json", "r", encoding="utf-8") as f:
    DATOS = json.load(f)

TRACKS = {t["id"]: t for t in DATOS["tracks"]}


@app.get("/api/app")
def info_app():
    """Portada, preparación y preguntas generales."""
    return DATOS["app"]


@app.get("/api/tracks")
def listar_tracks():
    """Resumen de los tracks para las tarjetas de la portada."""
    return [
        {
            "id": t["id"],
            "numero": t["numero"],
            "title": t["title"],
            "subtitle": t["subtitle"],
            "description": t["description"],
            "icon": t["icon"],
            "color": t["color"],
            "herramienta": t["herramienta"],
            "estimatedMinutes": t["estimatedMinutes"],
            "stepCount": len(t["steps"]),
        }
        for t in DATOS["tracks"]
    ]


@app.get("/api/tracks/{track_id}")
def obtener_track(track_id: str):
    track = TRACKS.get(track_id)
    if not track:
        raise HTTPException(status_code=404, detail=f"No existe el track '{track_id}'")
    return track


# El frontend se monta al final para que las rutas /api tengan prioridad.
app.mount("/", StaticFiles(directory=str(AQUI / "frontend"), html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("DATABRICKS_APP_PORT", "8000")))
