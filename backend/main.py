from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
import asyncio
import json

from models import MatchState, DecisionSubmit, Leaderboard
from simulation import simulator
from scoring import process_decision, get_leaderboard
from firebase_client import init_firebase, get_db, get_status as firebase_status

app = FastAPI(title="IPL Coaching Simulator")

# Allow CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

simulation_task = None

@app.on_event("startup")
async def startup_event():
    global simulation_task
    # Init Firebase (graceful if no key present)
    init_firebase()
    # Start simulation background task
    simulation_task = asyncio.create_task(simulator.run())

@app.get("/api/state", response_model=MatchState)
async def get_state():
    state = simulator.get_current_state()
    if not state:
        raise HTTPException(status_code=404, detail="Simulation not running")
    return state

@app.post("/api/decision")
async def submit_decision(decision: DecisionSubmit):
    result = process_decision(decision)
    return result

@app.get("/api/leaderboard")
async def fetch_leaderboard():
    return {"leaderboard": get_leaderboard()}

@app.get("/api/firebase-status")
async def firebase_status_endpoint():
    return {"connected": firebase_status()}

@app.get("/api/stream")
async def stream_match_state():
    """SSE endpoint that streams live match state updates every 2 seconds."""
    async def event_generator():
        while True:
            state = simulator.get_current_state()
            if state:
                data = json.dumps(state.model_dump())
                yield f"data: {data}\n\n"
            await asyncio.sleep(2)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

# Mount frontend
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

