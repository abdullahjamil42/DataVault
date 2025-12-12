"""MongoDB document models using Beanie ODM."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field
from beanie import Document


# Enums
class JobStatus(str, Enum):
    """Curation job status."""
    PENDING = "pending"
    RUNNING = "running"
    CLEANING = "cleaning"
    QA = "qa"
    EXPORTING = "exporting"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DataSource(str, Enum):
    """Dataset source platforms."""
    KAGGLE = "kaggle"
    GITHUB = "github"
    HUGGINGFACE = "huggingface"
    PAPERS_WITH_CODE = "papers_with_code"
    CUSTOM = "custom"


# MongoDB Document Models (using Beanie)
class Dataset(Document):
    """Dataset document model."""
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    source: str
    source_url: Optional[str] = None
    trend_score: float = 0.0
    quality_score: Optional[float] = None
    download_count: int = 0
    star_count: int = 0
    fork_count: int = 0
    citation_count: int = 0
    tags: List[str] = Field(default_factory=list)
    domain: Optional[str] = None
    format: Optional[str] = None
    size_bytes: Optional[int] = None
    row_count: Optional[int] = None
    column_count: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_synced_at: Optional[datetime] = None
    archived: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Settings:
        name = "datasets"
        indexes = [
            "name",
            "source",
            "domain",
            "trend_score",
            [("name", "text"), ("description", "text")],
        ]


class CurationJob(Document):
    """Curation job document model."""
    job_id: UUID = Field(default_factory=uuid4)
    status: JobStatus = JobStatus.PENDING
    source_type: str
    source_path: str
    source_config: Dict[str, Any] = Field(default_factory=dict)
    user_id: Optional[str] = None
    dataset_id: Optional[UUID] = None
    dataset_name: Optional[str] = None
    progress: float = 0.0
    current_stage: Optional[str] = None
    stages_completed: List[str] = Field(default_factory=list)
    error_message: Optional[str] = None
    error_traceback: Optional[str] = None
    result_path: Optional[str] = None
    results: Dict[str, Any] = Field(default_factory=dict)
    cleaning_config: Dict[str, Any] = Field(default_factory=dict)
    qa_config: Dict[str, Any] = Field(default_factory=dict)
    export_config: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Settings:
        name = "curation_jobs"
        indexes = [
            "job_id",
            "status",
            "dataset_id",
            "user_id",
            "created_at",
        ]


class TrendReport(Document):
    """Trend report document model."""
    report_id: UUID = Field(default_factory=uuid4)
    title: str
    summary: Optional[str] = None
    period_start: datetime
    period_end: datetime
    trending_datasets: List[UUID] = Field(default_factory=list)
    top_keywords: List[str] = Field(default_factory=list)
    top_domains: List[str] = Field(default_factory=list)
    domain_distribution: Dict[str, int] = Field(default_factory=dict)
    growth_metrics: Dict[str, float] = Field(default_factory=dict)
    insights: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None
    
    class Settings:
        name = "trend_reports"
        indexes = [
            "report_id",
            "period_start",
            "period_end",
            "created_at",
        ]


class QualityCheck(Document):
    """Quality check document model."""
    check_id: UUID = Field(default_factory=uuid4)
    dataset_id: UUID
    check_name: str
    check_type: str
    passed: bool
    score: Optional[float] = None
    severity: str = "info"  # info, warning, error, critical
    message: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)
    suggestions: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "quality_checks"
        indexes = [
            "check_id",
            "dataset_id",
            "check_type",
            "passed",
            "created_at",
        ]


class APIUsageLog(Document):
    """API usage log document model."""
    log_id: UUID = Field(default_factory=uuid4)
    endpoint: str
    method: str
    status_code: int
    response_time_ms: float
    user_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    request_payload_size: Optional[int] = None
    response_payload_size: Optional[int] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "api_usage_logs"
        indexes = [
            "endpoint",
            "status_code",
            "timestamp",
            "user_id",
        ]


class LLMCallLog(Document):
    """LLM API call log document model."""
    call_id: UUID = Field(default_factory=uuid4)
    model: str
    operation: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost: float = 0.0
    latency_ms: float
    success: bool
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "llm_call_logs"
        indexes = [
            "model",
            "operation",
            "success",
            "timestamp",
        ]


class Conversation(Document):
    """Conversation document model for chat history."""
    conversation_id: UUID = Field(default_factory=uuid4)
    user_id: Optional[str] = None
    messages: List[Dict[str, Any]] = Field(default_factory=list)
    dataset_ids: List[UUID] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "conversations"
        indexes = [
            "conversation_id",
            "user_id",
            "created_at",
        ]


# Pydantic models for API requests/responses
class DatasetCreate(BaseModel):
    """Dataset creation request."""
    name: str
    description: Optional[str] = None
    source: str
    source_url: Optional[str] = None
    domain: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DatasetUpdate(BaseModel):
    """Dataset update request."""
    name: Optional[str] = None
    description: Optional[str] = None
    trend_score: Optional[float] = None
    quality_score: Optional[float] = None
    tags: Optional[List[str]] = None
    domain: Optional[str] = None
    archived: Optional[bool] = None


class DatasetResponse(BaseModel):
    """Dataset API response."""
    id: UUID
    name: str
    description: Optional[str]
    source: str
    source_url: Optional[str]
    trend_score: float
    quality_score: Optional[float]
    download_count: int
    star_count: int
    tags: List[str]
    domain: Optional[str]
    created_at: datetime
    updated_at: datetime


class CurationJobCreate(BaseModel):
    """Curation job creation request."""
    source_type: str
    source_path: str
    source_config: Dict[str, Any] = Field(default_factory=dict)
    cleaning_config: Dict[str, Any] = Field(default_factory=dict)
    qa_config: Dict[str, Any] = Field(default_factory=dict)


class CurationJobResponse(BaseModel):
    """Curation job API response."""
    job_id: UUID
    status: JobStatus
    source_type: str
    source_path: str
    dataset_id: Optional[UUID] = None
    dataset_name: Optional[str] = None
    progress: float
    current_stage: Optional[str]
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class TrendReportResponse(BaseModel):
    """Trend report API response."""
    report_id: UUID
    title: str
    summary: Optional[str]
    period_start: datetime
    period_end: datetime
    top_keywords: List[str]
    top_domains: List[str]
    created_at: datetime


# Additional API Request/Response Models
class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    services: Dict[str, bool]


class DatasetSearchRequest(BaseModel):
    """Dataset search request."""
    query: Optional[str] = None
    source: Optional[str] = None
    domain: Optional[str] = None
    tags: Optional[List[str]] = None
    min_quality_score: Optional[float] = None
    limit: int = 50
    offset: int = 0


class SemanticSearchRequest(BaseModel):
    """Semantic search request."""
    query: str
    limit: int = 10


class SemanticSearchResult(BaseModel):
    """Semantic search result."""
    dataset_id: UUID
    name: str
    description: Optional[str]
    similarity_score: float
    source: str
    trend_score: float


class CurationJobRequest(BaseModel):
    """Curation job request (alias for CurationJobCreate)."""
    source_type: str
    source_path: str
    user_id: Optional[str] = Field(default=None)
    source_config: Optional[Dict[str, Any]] = Field(default=None)
    cleaning_config: Optional[Dict[str, Any]] = Field(default=None)
    qa_config: Optional[Dict[str, Any]] = Field(default=None)


class ChatRequest(BaseModel):
    """Chat request."""
    message: str
    conversation_id: Optional[UUID] = None
    dataset_ids: Optional[List[UUID]] = None
    include_sources: bool = True


class ChatResponse(BaseModel):
    """Chat response."""
    response: str
    conversation_id: UUID
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    services: Dict[str, bool] = Field(default_factory=dict)
