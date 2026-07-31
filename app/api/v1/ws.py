import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(prefix="/runs", tags=["HITL WebSocket"])

@router.websocket("/{run_id}/hitl")
async def websocket_hitl_endpoint(websocket: WebSocket, run_id: str):
    await websocket.accept()
    try:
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
            
            response = {
                "event": "hitl_received",
                "run_id": run_id,
                "action": action,
                "status": "processed",
                "message": f"HITL action '{action}' acknowledged."
            }
            await websocket.send_json(response)
    except WebSocketDisconnect:
        pass
