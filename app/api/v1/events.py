import asyncio
import json
import time
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.run import WorkflowRun

router = APIRouter(prefix="/runs", tags=["Events Telemetry (SSE)"])

@router.get("/{run_id}/events")
async def stream_run_events(run_id: str, db: Session = Depends(get_db)):
    run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    async def event_generator():
        yield f"data: {json.dumps({'event': 'node_started', 'run_id': run_id, 'status': run.status, 'timestamp': time.time()})}\n\n"
        await asyncio.sleep(0.5)
        
        yield f"data: {json.dumps({'event': 'node_completed', 'run_id': run_id, 'status': run.status, 'timestamp': time.time()})}\n\n"
        await asyncio.sleep(0.5)

        if run.status == "completed":
            yield f"data: {json.dumps({'event': 'run_completed', 'run_id': run_id, 'result': run.result_artifact, 'timestamp': time.time()})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
