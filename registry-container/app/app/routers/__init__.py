from fastapi import APIRouter

from app.routers.service import router as service_router

router = APIRouter(prefix="/api")
router.include_router(service_router)
