import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.database import SessionLocal
from app.models.run import WorkflowRun

router = APIRouter(prefix="/runs", tags=["HITL WebSocket"])

@router.websocket("/{run_id}/hitl")
async def websocket_hitl_endpoint(websocket: WebSocket, run_id: str):
    await websocket.accept()
    db = SessionLocal()
    try:
        run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
        if not run:
            await websocket.send_json({"error": "Run not found"})
            await websocket.close()
            return

        await websocket.send_json({
            "event": "connected",
            "run_id": run_id,
            "message": "Connected to HITL WebSocket channel."
        })
        
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            action = payload.get("action")
            feedback = payload.get("feedback", "")
            
            if action == "approve":
                run.status = "completed"
                run.error_message = None
            elif action == "reject":
                run.status = "failed"
                run.error_message = f"Rejected with feedback: {feedback or 'No feedback provided'}"
            
            db.commit()
            
            response = {
                "event": "hitl_received",
                "run_id": run_id,
                "action": action,
                "status": run.status,
                "message": f"HITL action '{action}' acknowledged and DB updated."
            }
            await websocket.send_json(response)
    except WebSocketDisconnect:
        pass
    finally:
        db.close()
