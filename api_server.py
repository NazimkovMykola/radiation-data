"""Minimal backend that exposes UkrHMC radiation data to a frontend.

Run with:
    pip install fastapi uvicorn aiohttp
    uvicorn api_server:app --reload --port 8000

Then your React app can call:
    GET http://localhost:8000/api/radiation
    GET http://localhost:8000/api/radiation/33614
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from dataclasses import asdict

from aiohttp import ClientSession
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Point this import at wherever the ukrhmc package actually lives,
# e.g. `from ukrhmc import UkrHMCClient` if you installed/packaged it.
from ukrhmc import UkrHMCClient
from ukrhmc.errors import UkrHMCError

state: dict[str, object] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    """Create one shared aiohttp session + client for the app's lifetime."""
    session = ClientSession()
    state["session"] = session
    state["client"] = UkrHMCClient(session)
    yield
    await session.close()


app = FastAPI(lifespan=lifespan)

# Allow your React dev server (e.g. http://localhost:5173 or :3000) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your actual frontend origin in production
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _client() -> UkrHMCClient:
    return state["client"]  # type: ignore[return-value]


@app.get("/api/radiation")
async def get_all_radiation() -> list[dict]:
    """Return radiation stations + latest observations, joined into one list."""
    try:
        stations, observations = await _client().async_get_radiation_data()
    except UkrHMCError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    result = []
    for station_id, station in stations.items():
        observation = observations.get(station_id)
        result.append(
            {
                "station": asdict(station),
                "observation": asdict(observation) if observation else None,
            }
        )
    return result


@app.get("/api/radiation/{station_id}")
async def get_station_radiation(station_id: int) -> dict:
    """Return radiation data for exactly one station."""
    try:
        stations, observations = await _client().async_get_radiation_data()
    except UkrHMCError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    station = stations.get(station_id)
    if station is None:
        raise HTTPException(status_code=404, detail=f"Станція {station_id} не знайдена")

    observation = observations.get(station_id)
    return {
        "station": asdict(station),
        "observation": asdict(observation) if observation else None,
    }
