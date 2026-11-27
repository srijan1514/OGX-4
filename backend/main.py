import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure repo root is in sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.core.config import settings
from backend.core.database import init_db
from backend.ml.registry import ml_registry
from backend.api import (
    auth_routes,
    task_routes,
    agent_routes,
    stream_routes,
    ml_routes,
    evaluation_routes,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure tables exist and ML registry initialized
    init_db()
    ml_registry.initialize_registry()
    yield

app = FastAPI(
    title="VYRO-X — Human Intelligence. Agent Evolution.",
    description="Stateful Human-Agent Collaborative Workspace API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(auth_routes.router, prefix="/api")
app.include_router(task_routes.router, prefix="/api")
app.include_router(agent_routes.router, prefix="/api")
app.include_router(agent_routes.router, prefix="")  # Backward compatible routes
app.include_router(stream_routes.router, prefix="")
app.include_router(ml_routes.router, prefix="/api")
app.include_router(evaluation_routes.router, prefix="/api")

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "VYRO-X Backend",
        "tagline": settings.PROJECT_TAGLINE,
        "version": "1.0.0",
        "port": 8000,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
