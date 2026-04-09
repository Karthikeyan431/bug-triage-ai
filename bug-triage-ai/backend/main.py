import logging
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.github_listener import router as github_router
from app.dashboard_api import router as dashboard_router

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Bug Triage AI Agent",
    description="Automated bug triage system with AI-powered severity classification",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(github_router, prefix="/api", tags=["github"])
app.include_router(dashboard_router, prefix="/api", tags=["dashboard"])


@app.on_event("startup")
async def startup_event():
    logger.info("Initializing database...")
    init_db()
    logger.info("Bug Triage AI Agent started successfully")


@app.get("/")
async def root():
    return {
        "message": "Bug Triage AI Agent API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    from app import config
    port = config.get_server_port()
    uvicorn.run(app, host="0.0.0.0", port=port)