"""
Project verification script - checks that all required files exist.
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).parent

REQUIRED_FILES = [
    # Configuration
    "requirements.txt",
    "pyproject.toml",
    ".env.example",
    ".gitignore",
    ".dockerignore",
    "README.md",
    "QUICKSTART.md",
    
    # Config
    "src/config/default.yaml",
    "src/config/production.yaml",
    
    # Database
    "src/db/__init__.py",
    "src/db/schema.sql",
    "src/db/postgres.py",
    "src/db/vector_store.py",
    
    # API
    "src/api/__init__.py",
    "src/api/main.py",
    "src/api/models.py",
    "src/api/routes/__init__.py",
    "src/api/routes/trends.py",
    "src/api/routes/curation.py",
    "src/api/routes/catalog.py",
    "src/api/routes/chat.py",
    
    # Agents
    "src/agents/__init__.py",
    "src/agents/trend_analysis.py",
    "src/agents/catalog_manager.py",
    "src/agents/scraper.py",
    "src/agents/cleaner.py",
    "src/agents/qa_agent.py",
    "src/agents/exporter.py",
    
    # Integrations
    "src/integrations/__init__.py",
    "src/integrations/kaggle.py",
    "src/integrations/github.py",
    "src/integrations/huggingface.py",
    
    # Tasks
    "src/tasks/__init__.py",
    "src/tasks/celery_tasks.py",
    
    # Utils
    "src/utils/__init__.py",
    "src/utils/config.py",
    "src/utils/logging.py",
    "src/utils/retry.py",
    
    # Docker
    "docker/docker-compose.yml",
    "docker/Dockerfile.api",
    "docker/Dockerfile.worker",
    "docker/prometheus.yml",
    
    # Tests
    "tests/__init__.py",
    "tests/conftest.py",
    "tests/unit/__init__.py",
    "tests/unit/test_agents.py",
    "tests/integration/__init__.py",
    "tests/integration/test_api.py",
    
    # CI/CD
    ".github/workflows/ci.yml",
]


def check_files():
    """Check if all required files exist."""
    missing = []
    present = []
    
    for filepath in REQUIRED_FILES:
        full_path = BASE_DIR / filepath
        if full_path.exists():
            present.append(filepath)
        else:
            missing.append(filepath)
    
    return present, missing


def main():
    """Run verification."""
    print("=" * 70)
    print("🔍 Dataset Assistant - Project Verification")
    print("=" * 70)
    
    present, missing = check_files()
    
    print(f"\n✅ Files Present: {len(present)}/{len(REQUIRED_FILES)}")
    print(f"❌ Files Missing: {len(missing)}")
    
    if missing:
        print("\n⚠️  Missing Files:")
        for f in missing:
            print(f"   - {f}")
        print("\n💡 Run 'python bootstrap.py' to generate missing files")
        sys.exit(1)
    else:
        print("\n🎉 All required files are present!")
        print("\n📝 Next Steps:")
        print("   1. Copy .env.example to .env")
        print("   2. Add your API keys to .env")
        print("   3. Run: docker-compose -f docker/docker-compose.yml up -d")
        print("   4. Visit: http://localhost:8000/docs")
        print("\n✨ Project is ready for deployment!")
        sys.exit(0)


if __name__ == "__main__":
    main()
