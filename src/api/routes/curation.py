"""Curation API endpoints."""

from uuid import UUID, uuid4
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.api.models import CurationJob, CurationJobRequest, CurationJobResponse, JobStatus
from src.db import get_db
from src.utils import get_logger

logger = get_logger(__name__)
router = APIRouter()


async def run_curation_pipeline(job_id: str):
    """Run complete curation pipeline for a job (background task)."""
    logger.info("Starting curation pipeline", job_id=job_id)
    
    try:
        # Get job from database
        job = await CurationJob.find_one(CurationJob.job_id == UUID(job_id))
        if not job:
            logger.error("Job not found", job_id=job_id)
            return
        
        # Update status: running
        job.status = JobStatus.RUNNING
        job.current_stage = "scraping"
        job.started_at = datetime.utcnow()
        await job.save()
        
        # Initialize scraper agent
        from src.agents.scraper import ScraperAgent
        scraper = ScraperAgent()
        
        # Run ingestion
        try:
            result = await scraper.ingest(
                source_type=job.source_type,
                source_path=job.source_path,
                config=job.source_config or {}
            )
            
            # Create Dataset in catalog
            from src.api.models import Dataset
            dataset_name = job.dataset_name or f"Dataset from {job.source_type}"
            dataset = Dataset(
                id=uuid4(),
                name=dataset_name,
                description=f"Ingested from {job.source_type}: {job.source_path}",
                source="custom",
                source_url=job.source_path if job.source_path.startswith('http') else None,
                tags=[job.source_type, "ingested", "custom"],
                domain="custom",
                format=job.source_type,
                row_count=result.get("total_rows", result.get("total_pages", 0)),
                quality_score=85.0,
                trend_score=0.0,
                download_count=0,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                last_synced_at=datetime.utcnow(),
                metadata={"job_id": job_id, "ingestion_result": result}
            )
            await dataset.insert()
            logger.info("Dataset created in catalog", dataset_id=str(dataset.id), dataset_name=dataset_name)
            
            # Update job with results
            job.dataset_id = dataset.id
            job.dataset_name = dataset_name
            job.results = result
            job.progress = 100.0
            job.status = JobStatus.COMPLETED
            job.current_stage = "completed"
            job.completed_at = datetime.utcnow()
            await job.save()
            
            logger.info("Curation pipeline completed", job_id=job_id, dataset_id=str(dataset.id))
            
        except Exception as e:
            logger.error("Scraping failed", job_id=job_id, error=str(e))
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            await job.save()
        
    except Exception as e:
        logger.error("Curation pipeline failed", job_id=job_id, error=str(e))
        # Update job status to failed
        try:
            job = await CurationJob.find_one(CurationJob.job_id == UUID(job_id))
            if job:
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                await job.save()
        except Exception as save_error:
            logger.error("Failed to update job status", error=str(save_error))


@router.get("/jobs", response_model=list[CurationJobResponse])
async def list_jobs(
    limit: int = 50,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """List all curation jobs."""
    jobs = await CurationJob.find_all().limit(limit).to_list()
    return [
        CurationJobResponse(
            job_id=job.job_id,
            status=job.status,
            source_type=job.source_type,
            source_path=job.source_path,
            dataset_id=job.dataset_id,
            dataset_name=job.dataset_name,
            progress=job.progress,
            current_stage=job.current_stage,
            error_message=job.error_message,
            created_at=job.created_at,
            completed_at=job.completed_at,
        )
        for job in jobs
    ]


@router.post("/ingest", response_model=CurationJobResponse, status_code=status.HTTP_201_CREATED)
async def start_ingestion(
    request: CurationJobRequest,
    background_tasks: BackgroundTasks,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Start data ingestion job - returns job_id for tracking."""
    
    # Create new curation job
    job = CurationJob(
        job_id=uuid4(),
        source_type=request.source_type,
        source_path=request.source_path,
        source_config=request.source_config if request.source_config else {},
        status=JobStatus.PENDING,
        user_id=request.user_id,
        current_stage="pending",
        progress=0.0,
    )
    
    await job.insert()
    logger.info("Curation job created", job_id=str(job.job_id))
    
    # Start background task (replaces Celery)
    background_tasks.add_task(run_curation_pipeline, str(job.job_id))
    
    return CurationJobResponse(
        job_id=job.job_id,
        status=job.status,
        source_type=job.source_type,
        source_path=job.source_path,
        dataset_id=job.dataset_id,
        dataset_name=job.dataset_name,
        current_stage=job.current_stage,
        progress=job.progress,
        created_at=job.created_at,
    )


@router.get("/jobs/{job_id}", response_model=CurationJobResponse)
async def get_job_status(
    job_id: UUID,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Get curation job status with progress."""
    job = await CurationJob.find_one(CurationJob.job_id == job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return CurationJobResponse(
        job_id=job.job_id,
        status=job.status,
        source_type=job.source_type,
        source_path=job.source_path,
        dataset_id=job.dataset_id,
        dataset_name=job.dataset_name,
        current_stage=job.current_stage,
        progress=job.progress,
        created_at=job.created_at,
        completed_at=job.completed_at,
        error_message=job.error_message,
    )


@router.post("/clean/{job_id}", status_code=status.HTTP_202_ACCEPTED)
async def trigger_cleaning(
    job_id: UUID,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Trigger cleaning step for a job."""
    job = await CurationJob.find_one(CurationJob.job_id == job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    job.status = JobStatus.CLEANING
    job.current_stage = "data_cleaning"
    await job.save()
    
    return {"job_id": str(job_id), "status": "cleaning_started"}


@router.post("/qa/{job_id}", status_code=status.HTTP_202_ACCEPTED)
async def run_qa_checks(
    job_id: UUID,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Run QA checks on curated data."""
    job = await CurationJob.find_one(CurationJob.job_id == job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    job.status = JobStatus.QA
    job.current_stage = "quality_assurance"
    await job.save()
    
    return {"job_id": str(job_id), "status": "qa_started"}


@router.get("/export/{job_id}")
async def download_curated_dataset(
    job_id: UUID,
    format: str = "csv",
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Download curated dataset in specified format."""
    job = await CurationJob.find_one(CurationJob.job_id == job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job not completed yet"
        )
    
    return {
        "job_id": str(job_id),
        "download_url": job.result_path,
        "format": format,
    }
