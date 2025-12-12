"""Trends API endpoints."""

from datetime import datetime, timedelta
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.api.models import Dataset, DatasetResponse, TrendReport, TrendReportResponse
from src.db import get_db
from src.utils import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/datasets", response_model=List[DatasetResponse])
async def get_trending_datasets(
    limit: int = 50,
    days: int = 30,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Get trending datasets."""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    # Query trending datasets
    filter_query = {
        "archived": False,
        "last_synced_at": {"$gte": cutoff_date}
    }
    logger.info("Querying trending datasets", filter=filter_query, cutoff=cutoff_date, limit=limit)
    datasets = await Dataset.find(filter_query).sort("-trend_score").limit(limit).to_list()
    logger.info("Trending datasets query completed", count=len(datasets))
    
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
async def get_dataset_details(
    dataset_id: UUID,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Get dataset details with trend metrics."""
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


@router.post("/analyze", status_code=status.HTTP_202_ACCEPTED)
async def trigger_trend_analysis():
    """Trigger manual trend analysis."""
    try:
        from src.agents.trend_analyzer import run_trend_analysis
        
        # Run analysis in background
        import asyncio
        asyncio.create_task(run_trend_analysis())
        
        logger.info("Trend analysis triggered")
        return {
            "status": "analysis_queued",
            "message": "Trend analysis started in background"
        }
    except Exception as e:
        logger.error(f"Failed to trigger trend analysis: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


@router.get("/reports/latest", response_model=TrendReportResponse)
async def get_latest_report(
    report_type: str = "weekly",
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Get latest trend report with charts and metrics."""
    # Beanie's find_one does not support sort; use find().sort().first_or_none()
    report = await TrendReport.find(
        {"report_type": report_type}
    ).sort("-created_at").first_or_none()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No reports found"
        )
    
    return TrendReportResponse(
        report_id=report.report_id,
        title=report.title,
        summary=report.summary,
        period_start=report.period_start,
        period_end=report.period_end,
        top_keywords=report.top_keywords,
        top_domains=report.top_domains,
        created_at=report.created_at,
    )
