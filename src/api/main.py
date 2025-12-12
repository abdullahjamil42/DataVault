"""Main FastAPI application."""

import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import Counter, Histogram, generate_latest
from starlette.responses import Response

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from src.api.models import HealthResponse
from src.api.routes import catalog, chat, curation, trends
from src.db import check_db_health, init_db
from src.utils import configure_logging, get_config, get_logger

logger = get_logger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration",
    ["method", "endpoint"],
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    config = get_config()
    configure_logging(
        log_level=config.logging.level,
        log_format=config.logging.format,
    )
    logger.info("Starting DataVault API", version=config.app.version)
    
    # Initialize database
    await init_db()
    logger.info("Database initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down DataVault API")


# Create FastAPI app
app = FastAPI(
    title="DataVault API",
    description="Multi-agent AI system for research dataset discovery and curation",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware for logging and metrics
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests and record metrics."""
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Record metrics
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code,
    ).inc()
    
    REQUEST_DURATION.labels(
        method=request.method,
        endpoint=request.url.path,
    ).observe(duration)
    
    # Log request
    logger.info(
        "request_completed",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=int(duration * 1000),
    )
    
    return response


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        error=str(exc),
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "message": str(exc),
        },
    )


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    config = get_config()
    
    # Check services
    db_healthy = await check_db_health()
    
    services = {
        "database": db_healthy,
        "api": True,
    }
    
    overall_status = "healthy" if all(services.values()) else "unhealthy"
    
    return HealthResponse(
        status=overall_status,
        version=config.app.version,
        services=services,
    )


# Metrics endpoint
@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(content=generate_latest(), media_type="text/plain")


# Debug endpoint
@app.get("/debug/datasets")
async def debug_datasets():
    """Debug endpoint to test dataset queries."""
    from src.api.models import Dataset
    
    total = await Dataset.count()
    all_datasets = await Dataset.find_all().limit(5).to_list()
    filtered = await Dataset.find({"archived": False}).limit(5).to_list()
    
    return {
        "total_count": total,
        "all_datasets": [{"name": d.name, "archived": d.archived, "id": str(d.id)} for d in all_datasets],
        "filtered_not_archived": [{"name": d.name, "archived": d.archived} for d in filtered],
    }


# Include routers
app.include_router(trends.router, prefix="/api/v1/trends", tags=["Trends"])
app.include_router(curation.router, prefix="/api/v1/curate", tags=["Curation"])
app.include_router(catalog.router, prefix="/api/v1/catalog", tags=["Catalog"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])


# Root endpoint
@app.get("/")
async def root() -> Dict[str, Any]:
    """Root endpoint."""
    config = get_config()
    return {
        "name": config.app.name,
        "version": config.app.version,
        "docs_url": "/docs",
        "health_url": "/health",
    }


if __name__ == "__main__":
    import uvicorn
    
    config = get_config()
    uvicorn.run(
        "src.api.main:app",
        host=config.app.host,
        port=config.app.port,
        reload=config.app.environment == "development",
        workers=1 if config.app.environment == "development" else config.app.workers,
    )
