from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.projects import router as projects_router
from app.api.v1.documents import router as documents_router
from app.api.v1.patterns import router as patterns_router
from app.api.v1.workflows import router as workflows_router
from app.api.v1.events import router as events_router
from app.api.v1.ws import router as ws_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(projects_router)
api_v1_router.include_router(documents_router)
api_v1_router.include_router(patterns_router)
api_v1_router.include_router(workflows_router)
api_v1_router.include_router(events_router)
api_v1_router.include_router(ws_router)
