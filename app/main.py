from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from app.api.endpoints import router as asset_router
import logging

# Configure logging to prevent printing credentials
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("darkatlas")

app = FastAPI(
    title="DarkAtlas Asset Management System API",
    description="Backend API for tracking digital assets and their self-referential relationships.",
    version="1.0.0"
)

# Include Router
app.include_router(asset_router, prefix="/api/v1")

@app.get("/", include_in_schema=False)
async def root_redirect():
    return RedirectResponse(url="/docs")
