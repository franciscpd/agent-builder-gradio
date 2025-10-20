"""FastAPI main application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import conversations, agents

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="Agent Builder Platform API",
    version="0.1.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(
    conversations.router,
    prefix=f"{settings.api_prefix}/conversations",
    tags=["conversations"],
)
app.include_router(
    agents.router,
    prefix=f"{settings.api_prefix}/agents",
    tags=["agents"],
)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "docs_url": "/docs",
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

