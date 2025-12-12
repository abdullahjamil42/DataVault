"""
Populate trending datasets directly into MongoDB.
This script uses MongoDB (via Beanie) to insert sample trending datasets.
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta
from uuid import uuid4

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from src.db import init_db
from src.api.models import Dataset
from src.utils.logging import get_logger

logger = get_logger(__name__)

# Sample trending datasets
SAMPLE_DATASETS = [
    {
        "id": uuid4(),
        "name": "ImageNet",
        "description": "Large-scale image database for visual object recognition research with over 14 million images",
        "source": "kaggle",
        "source_url": "https://www.kaggle.com/c/imagenet-object-localization-challenge",
        "trend_score": 95.5,
        "quality_score": 98.0,
        "download_count": 150000,
        "star_count": 5000,
        "tags": ["computer-vision", "image-classification", "deep-learning"],
        "domain": "computer_vision",
        "format": "images",
        "row_count": 1281167,
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
    {
        "id": uuid4(),
        "name": "COCO Dataset",
        "description": "Common Objects in Context - Large-scale object detection, segmentation, and captioning dataset",
        "source": "github",
        "source_url": "https://github.com/cocodataset/cocoapi",
        "trend_score": 92.3,
        "quality_score": 96.5,
        "download_count": 120000,
        "star_count": 8500,
        "fork_count": 2100,
        "tags": ["object-detection", "segmentation", "computer-vision"],
        "domain": "computer_vision",
        "format": "images",
        "row_count": 330000,
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
    {
        "id": uuid4(),
        "name": "GLUE Benchmark",
        "description": "General Language Understanding Evaluation benchmark for NLP tasks",
        "source": "huggingface",
        "source_url": "https://huggingface.co/datasets/glue",
        "trend_score": 88.7,
        "quality_score": 94.0,
        "download_count": 85000,
        "star_count": 3200,
        "tags": ["nlp", "text-classification", "benchmark"],
        "domain": "natural_language_processing",
        "format": "text",
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
    {
        "id": uuid4(),
        "name": "Titanic Dataset",
        "description": "Classic dataset for binary classification - predict survival on the Titanic",
        "source": "kaggle",
        "source_url": "https://www.kaggle.com/c/titanic",
        "trend_score": 85.2,
        "quality_score": 90.0,
        "download_count": 200000,
        "star_count": 4500,
        "tags": ["classification", "tabular", "beginner-friendly"],
        "domain": "tabular",
        "row_count": 891,
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
    {
        "id": uuid4(),
        "name": "MNIST",
        "description": "Handwritten digit database for image classification - 70,000 images of digits 0-9",
        "source": "kaggle",
        "source_url": "https://www.kaggle.com/datasets/hojjatk/mnist-dataset",
        "trend_score": 82.1,
        "quality_score": 95.0,
        "download_count": 180000,
        "star_count": 6000,
        "tags": ["computer-vision", "image-classification", "mnist"],
        "domain": "computer_vision",
        "row_count": 70000,
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
    {
        "id": uuid4(),
        "name": "SQuAD 2.0",
        "description": "Stanford Question Answering Dataset - reading comprehension dataset with 150K+ questions",
        "source": "huggingface",
        "source_url": "https://huggingface.co/datasets/squad_v2",
        "trend_score": 87.5,
        "quality_score": 93.0,
        "download_count": 75000,
        "star_count": 2800,
        "tags": ["nlp", "question-answering", "reading-comprehension"],
        "domain": "natural_language_processing",
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
    {
        "id": uuid4(),
        "name": "COVID-19 Dataset",
        "description": "Comprehensive COVID-19 data including cases, deaths, and vaccinations worldwide",
        "source": "github",
        "source_url": "https://github.com/owid/covid-19-data",
        "trend_score": 91.2,
        "quality_score": 89.0,
        "download_count": 110000,
        "star_count": 7200,
        "fork_count": 3100,
        "tags": ["healthcare", "time-series", "covid-19"],
        "domain": "healthcare",
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
    {
        "id": uuid4(),
        "name": "Iris Dataset",
        "description": "Classic dataset for multiclass classification of iris flowers - perfect for beginners",
        "source": "kaggle",
        "source_url": "https://www.kaggle.com/datasets/uciml/iris",
        "trend_score": 78.3,
        "quality_score": 92.0,
        "download_count": 95000,
        "star_count": 3500,
        "tags": ["classification", "tabular", "beginner-friendly"],
        "domain": "tabular",
        "row_count": 150,
        "last_synced_at": datetime.utcnow(),
        "archived": False,
    },
]


async def main():
    """Populate MongoDB with sample datasets."""
    try:
        print("🚀 Initializing MongoDB connection...")
        await init_db()
        print("✅ MongoDB connected successfully\n")
        
        print(f"📊 Inserting {len(SAMPLE_DATASETS)} trending datasets...\n")
        
        inserted_count = 0
        for i, dataset_data in enumerate(SAMPLE_DATASETS, 1):
            try:
                # Check if dataset already exists
                existing = await Dataset.find_one(
                    Dataset.name == dataset_data["name"],
                    Dataset.source == dataset_data["source"]
                )
                
                if existing:
                    print(f"⚠️  [{i}/{len(SAMPLE_DATASETS)}] {dataset_data['name']} - Already exists, skipping")
                    continue
                
                # Create and insert dataset
                dataset = Dataset(**dataset_data)
                await dataset.insert()
                inserted_count += 1
                
                print(f"✅ [{i}/{len(SAMPLE_DATASETS)}] {dataset_data['name']}")
                print(f"   Source: {dataset_data['source']} | Trend Score: {dataset_data['trend_score']} | Quality: {dataset_data.get('quality_score', 'N/A')}")
                
            except Exception as e:
                print(f"❌ [{i}/{len(SAMPLE_DATASETS)}] Failed to insert {dataset_data['name']}: {str(e)}")
                logger.error(f"Failed to insert dataset", dataset=dataset_data['name'], error=str(e))
        
        print(f"\n🎉 Successfully inserted {inserted_count} new datasets!")
        
        # Optional: populate vector store for semantic search
        try:
            from src.db.vector_store import VectorStore
            vs = VectorStore()
            # Fetch inserted datasets to add to vector store
            datasets = await Dataset.find(Dataset.archived == False).to_list()
            vs.add_datasets([d.dict() for d in datasets])
            print("🧠 Vector store populated with dataset embeddings")
        except Exception as e:
            print(f"⚠️ Skipped vector store population: {e}")
        
        # Show summary
        total_datasets = await Dataset.find(Dataset.archived == False).count()
        print(f"📈 Total datasets in catalog: {total_datasets}")
        
        # Show by domain
        print("\n📊 Datasets by domain:")
        from pymongo import DESCENDING
        pipeline = [
            {"$match": {"archived": False}},
            {"$group": {"_id": "$domain", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        results = await Dataset.aggregate(pipeline).to_list()
        for r in results:
            if r["_id"]:
                print(f"   {r['_id']}: {r['count']}")
        
        print("\n✅ Dataset population complete!")
        print("💡 You can now view them at: http://localhost:8000/docs")
        print("   Try: GET /api/v1/catalog/datasets")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        logger.error("Failed to populate datasets", error=str(e), exc_info=True)
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
