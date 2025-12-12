"""
Simple script to run the API locally without external dependencies for testing.
This creates a minimal version that doesn't require PostgreSQL, Redis, etc.
"""

import os
import sys
from pathlib import Path

# Set environment variables for local development
os.environ["ENVIRONMENT"] = "development"
os.environ["DATABASE_URL"] = "sqlite:///./test.db"  # Use SQLite for local testing
os.environ["REDIS_URL"] = "redis://localhost:6379/0"
os.environ["CHROMADB_HOST"] = "localhost"
os.environ["CHROMADB_PORT"] = "8000"

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("Starting Dataset Assistant API (Local Mode)")
    print("=" * 60)
    print("\nAPI will be available at:")
    print("  - Swagger UI: http://localhost:8000/docs")
    print("  - ReDoc: http://localhost:8000/redoc")
    print("  - Health Check: http://localhost:8000/health")
    print("\nNote: This is running in local mode without full database support.")
    print("For full functionality, use Docker Compose.\n")
    print("=" * 60)
    
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
