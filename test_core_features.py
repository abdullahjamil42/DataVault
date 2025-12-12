"""Quick test script to verify core functionality."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()


async def test_core_features():
    """Test all core features."""
    
    print("🧪 Testing Core Features\n")
    print("=" * 60)
    
    # Test 1: Database Connection
    print("\n1️⃣ Testing MongoDB Connection...")
    try:
        from src.db import init_db, check_db_health
        await init_db()
        healthy = await check_db_health()
        print(f"   ✅ MongoDB: {'Connected' if healthy else 'Failed'}")
    except Exception as e:
        print(f"   ❌ MongoDB Error: {e}")
        return
    
    # Test 2: Vector Store
    print("\n2️⃣ Testing Vector Store...")
    vs = None
    try:
        from src.db.vector_store import VectorStore
        vs = VectorStore()
        print("   ✅ Vector Store: Initialized")
    except Exception as e:
        print(f"   ❌ Vector Store Error: {e}")
        print("   💡 Start ChromaDB: docker-compose -f docker/docker-compose-lite.yml up -d")
    
    # Test 3: Scraper Agent
    print("\n3️⃣ Testing Scraper Agent...")
    try:
        from src.agents.scraper import ScraperAgent
        scraper = ScraperAgent()
        
        # Test with a simple CSV URL
        result = await scraper.ingest(
            source_type="csv",
            source_path="https://raw.githubusercontent.com/datasets/gdp/master/data/gdp.csv",
            config={}
        )
        row_count = result.get('row_count', 0)
        if row_count > 0:
            print(f"   ✅ Scraper: Ingested {row_count} rows")
        else:
            print(f"   ⚠️  Scraper: Completed but got 0 rows (URL may have issues)")
            print(f"      Result: {result}")
    except Exception as e:
        print(f"   ⚠️  Scraper: {e}")
    
    # Test 4: Trend Analyzer
    print("\n4️⃣ Testing Trend Analyzer...")
    try:
        from src.agents.trend_analyzer import BasicTrendAnalyzer
        analyzer = BasicTrendAnalyzer()
        
        # Try GitHub (doesn't require auth)
        github_datasets = await analyzer.analyze_github_datasets(limit=3)
        print(f"   ✅ Trend Analyzer: Found {len(github_datasets)} datasets")
    except Exception as e:
        print(f"   ⚠️  Trend Analyzer: {e}")
    
    # Test 5: Semantic Search
    print("\n5️⃣ Testing Semantic Search...")
    try:
        from src.api.models import Dataset
        
        # Check if we have datasets
        count = await Dataset.find(Dataset.archived == False).count()
        print(f"   ℹ️  Datasets in catalog: {count}")
        
        if vs is None:
            print("   ⚠️  Skipping semantic search (Vector Store not available)")
        elif count > 0:
            # Try semantic search
            results = vs.search_similar_datasets(
                query="machine learning datasets",
                n_results=3
            )
            print(f"   ✅ Semantic Search: Found {len(results)} results")
        else:
            print("   ⚠️  No datasets to search (run populate_datasets_mongodb.py first)")
    except Exception as e:
        print(f"   ❌ Semantic Search Error: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("\n✨ Core Features Test Complete!\n")
    
    if vs is None:
        print("⚠️  WARNING: ChromaDB not available")
        print("   To enable semantic search, ensure ChromaDB is running:")
        print("   cd docker && docker-compose -f docker-compose-lite.yml up -d chromadb\n")
    
    # Check critical services
    if vs is None:
        print("⚠️  WARNING: ChromaDB not running!")
        print("   Run: docker-compose -f docker/docker-compose-lite.yml up -d")
        print()
    
    print("📋 Next Steps:")
    print("   1. Start backend: uvicorn src.api.main:app --reload")
    print("   2. Start frontend: cd frontend && npm run dev")
    print("   3. Visit: http://localhost:5173")
    print("\n💡 API Endpoints:")
    print("   - GET  /api/v1/catalog/datasets")
    print("   - POST /api/v1/catalog/search/semantic")
    print("   - POST /api/v1/curate/ingest")
    print("   - POST /api/v1/trends/analyze")
    print("   - POST /api/v1/chat")
    print()


if __name__ == "__main__":
    asyncio.run(test_core_features())
