from fastapi import APIRouter
from app.api.v1.endpoints import phishing, privacy, auth, dashboard

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(phishing.router, prefix="/phishing", tags=["phishing"])
api_router.include_router(privacy.router, prefix="/privacy", tags=["privacy"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
