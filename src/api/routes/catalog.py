"""Catalog API endpoints."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.api.models import (
    Dataset,
    DatasetResponse,
    DatasetSearchRequest,
    SemanticSearchRequest,
    SemanticSearchResult,
)
from src.db import get_db
from src.db.vector_store import VectorStore
from src.utils import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/datasets", response_model=List[DatasetResponse])
async def search_datasets(
    query: str = None,
    source: str = None,
    domain: str = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Search datasets in catalog with filters."""
    # Build query filter
    filter_dict = {"archived": False}
    
    if source:
        filter_dict["source"] = source
    if domain:
        filter_dict["domain"] = domain
    
    # Text search if query provided
    if query:
        filter_dict["$or"] = [
            {"name": {"$regex": query, "$options": "i"}},
            {"description": {"$regex": query, "$options": "i"}},
        ]
    
    # Query datasets
    datasets = await Dataset.find(filter_dict).sort("-trend_score").skip(offset).limit(limit).to_list()
    
    logger.info("Dataset search completed", results=len(datasets))
    
    # Convert to response models
    return [
        DatasetResponse(
            id=d.id,
            name=d.name,
            description=d.description,
            source=d.source,
            source_url=d.source_url,
            trend_score=d.trend_score,
            quality_score=d.quality_score,
            download_count=d.download_count,
            star_count=d.star_count,
            tags=d.tags,
            domain=d.domain,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )
        for d in datasets
    ]


@router.get("/datasets/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(
    dataset_id: UUID,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Get dataset details with quality score."""
    dataset = await Dataset.find_one(Dataset.id == dataset_id)
    
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    return DatasetResponse(
        id=dataset.id,
        name=dataset.name,
        description=dataset.description,
        source=dataset.source,
        source_url=dataset.source_url,
        trend_score=dataset.trend_score,
        quality_score=dataset.quality_score,
        download_count=dataset.download_count,
        star_count=dataset.star_count,
        tags=dataset.tags,
        domain=dataset.domain,
        created_at=dataset.created_at,
        updated_at=dataset.updated_at,
    )


@router.post("/search/semantic", response_model=List[SemanticSearchResult])
async def semantic_search(request: SemanticSearchRequest):
    """RAG-powered semantic search across dataset catalog."""
    vector_store = VectorStore()
    results = vector_store.search_similar_datasets(
        query=request.query,
        n_results=request.limit,
    )
    logger.info("Semantic search completed", query=request.query, results=len(results))
    return results


@router.get("/similar/{dataset_id}", response_model=List[dict])
async def find_similar_datasets(
    dataset_id: UUID,
    n_results: int = 5,
):
    """Find similar datasets using vector similarity."""
    vector_store = VectorStore()
    similar = vector_store.find_similar_to_dataset(
        dataset_id=str(dataset_id),
        n_results=n_results,
    )
    logger.info("Similar datasets found", dataset_id=str(dataset_id), count=len(similar))
    return similar
