"""MongoDB database operations."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from beanie.operators import In, Or, RegEx, And, GT, GTE, LT, LTE
from pymongo import DESCENDING, ASCENDING

from src.api.models import Dataset, CurationJob, TrendReport, QualityCheck
from src.utils.logging import get_logger

logger = get_logger(__name__)


class DatabaseOperations:
    """Database operations for the application using MongoDB."""
    
    async def create_dataset(self, data: Dict[str, Any]) -> UUID:
        """Create a new dataset entry."""
        dataset = Dataset(**data)
        await dataset.insert()
        
        logger.info("Dataset created", dataset_id=str(dataset.id), name=dataset.name)
        return dataset.id
    
    async def get_dataset(self, dataset_id: UUID) -> Optional[Dict[str, Any]]:
        """Get dataset by ID."""
        dataset = await Dataset.find_one(Dataset.id == dataset_id)
        
        if dataset:
            return dataset.dict()
        return None
    
    async def update_dataset(self, dataset_id: UUID, data: Dict[str, Any]) -> bool:
        """Update dataset information."""
        data["updated_at"] = datetime.utcnow()
        
        dataset = await Dataset.find_one(Dataset.id == dataset_id)
        if not dataset:
            return False
        
        await dataset.set(data)
        logger.info("Dataset updated", dataset_id=str(dataset_id))
        return True
    
    async def search_datasets(
        self,
        query: Optional[str] = None,
        source: Optional[str] = None,
        domain: Optional[str] = None,
        tags: Optional[List[str]] = None,
        min_quality_score: Optional[float] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """Search datasets with filters."""
        
        # Build query conditions
        conditions = [Dataset.archived == False]
        
        if query:
            conditions.append(
                Or(
                    RegEx(Dataset.name, query, "i"),
                    RegEx(Dataset.description, query, "i")
                )
            )
        
        if source:
            conditions.append(Dataset.source == source)
        
        if domain:
            conditions.append(Dataset.domain == domain)
        
        if tags:
            conditions.append(In(Dataset.tags, tags))
        
        if min_quality_score is not None:
            conditions.append(GTE(Dataset.quality_score, min_quality_score))
        
        # Execute query
        datasets = await Dataset.find(
            *conditions
        ).sort([("trend_score", DESCENDING)]).skip(offset).limit(limit).to_list()
        
        logger.info(
            "Datasets searched",
            query=query,
            count=len(datasets),
            source=source,
            domain=domain
        )
        
        return [d.dict() for d in datasets]
    
    async def get_trending_datasets(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get trending datasets."""
        datasets = await Dataset.find(
            Dataset.archived == False
        ).sort([("trend_score", DESCENDING)]).limit(limit).to_list()
        
        return [d.dict() for d in datasets]
    
    async def get_datasets_by_domain(self, domain: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get datasets by domain."""
        datasets = await Dataset.find(
            Dataset.domain == domain,
            Dataset.archived == False
        ).sort([("trend_score", DESCENDING)]).limit(limit).to_list()
        
        return [d.dict() for d in datasets]
    
    async def semantic_search_datasets(
        self,
        query_embedding: List[float],
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Perform semantic search using embeddings."""
        # Note: This requires setting up vector search index in MongoDB
        # For now, return trending datasets as fallback
        logger.warning("Semantic search not implemented, returning trending datasets")
        return await self.get_trending_datasets(limit=limit)
    
    async def create_curation_job(self, data: Dict[str, Any]) -> UUID:
        """Create a new curation job."""
        job = CurationJob(**data)
        await job.insert()
        
        logger.info("Curation job created", job_id=str(job.job_id))
        return job.job_id
    
    async def get_curation_job(self, job_id: UUID) -> Optional[Dict[str, Any]]:
        """Get curation job by ID."""
        job = await CurationJob.find_one(CurationJob.job_id == job_id)
        
        if job:
            return job.dict()
        return None
    
    async def update_curation_job(self, job_id: UUID, data: Dict[str, Any]) -> bool:
        """Update curation job."""
        data["updated_at"] = datetime.utcnow()
        
        job = await CurationJob.find_one(CurationJob.job_id == job_id)
        if not job:
            return False
        
        await job.set(data)
        logger.info("Curation job updated", job_id=str(job_id))
        return True
    
    async def get_recent_curation_jobs(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent curation jobs."""
        jobs = await CurationJob.find().sort([("created_at", DESCENDING)]).limit(limit).to_list()
        
        return [j.dict() for j in jobs]
    
    async def create_trend_report(self, data: Dict[str, Any]) -> UUID:
        """Create a new trend report."""
        report = TrendReport(**data)
        await report.insert()
        
        logger.info("Trend report created", report_id=str(report.report_id))
        return report.report_id
    
    async def get_latest_trend_report(self) -> Optional[Dict[str, Any]]:
        """Get the most recent trend report."""
        report = await TrendReport.find().sort([("created_at", DESCENDING)]).first_or_none()
        
        if report:
            return report.dict()
        return None
    
    async def create_quality_check(self, data: Dict[str, Any]) -> UUID:
        """Create a quality check record."""
        check = QualityCheck(**data)
        await check.insert()
        
        logger.info("Quality check created", check_id=str(check.check_id), dataset_id=str(data.get('dataset_id')))
        return check.check_id
    
    async def get_quality_checks_for_dataset(self, dataset_id: UUID) -> List[Dict[str, Any]]:
        """Get all quality checks for a dataset."""
        checks = await QualityCheck.find(
            QualityCheck.dataset_id == dataset_id
        ).sort([("created_at", DESCENDING)]).to_list()
        
        return [c.dict() for c in checks]
    
    async def get_dataset_count(self) -> int:
        """Get total number of datasets."""
        return await Dataset.find(Dataset.archived == False).count()
    
    async def get_dataset_count_by_domain(self) -> Dict[str, int]:
        """Get dataset count by domain."""
        # Using aggregation
        pipeline = [
            {"$match": {"archived": False}},
            {"$group": {"_id": "$domain", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        
        results = await Dataset.aggregate(pipeline).to_list()
        return {r["_id"]: r["count"] for r in results if r["_id"]}
    
    async def archive_dataset(self, dataset_id: UUID) -> bool:
        """Archive a dataset."""
        return await self.update_dataset(dataset_id, {"archived": True})
    
    async def unarchive_dataset(self, dataset_id: UUID) -> bool:
        """Unarchive a dataset."""
        return await self.update_dataset(dataset_id, {"archived": False})
    
    async def delete_dataset(self, dataset_id: UUID) -> bool:
        """Delete a dataset permanently."""
        dataset = await Dataset.find_one(Dataset.id == dataset_id)
        if not dataset:
            return False
        
        await dataset.delete()
        logger.info("Dataset deleted", dataset_id=str(dataset_id))
        return True
