from fastapi import APIRouter

from app.routers.notifs import router as notifs_router
from app.routers.subscriptions import router as subscriptions_router

router = APIRouter(prefix="/api")
router.include_router(notifs_router)
router.include_router(subscriptions_router)
