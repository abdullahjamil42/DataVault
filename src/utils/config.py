"""Configuration management."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class AppConfig(BaseModel):
    """Application configuration."""
    name: str = "dataset-assistant"
    version: str = "1.0.0"
    environment: str = "development"
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    log_level: str = "INFO"


class SecurityConfig(BaseModel):
    """Security configuration."""
    secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    api_rate_limit: int = 100


class LLMApiKeys(BaseModel):
    """LLM API keys."""
    groq: str


class LLMConfig(BaseModel):
    """LLM configuration."""
    provider: str = "groq"
    model: str = "llama-3.1-70b-versatile"
    temperature: float = 0.7
    max_tokens: int = 2000
    fallback_models: list = Field(default_factory=list)
    api_keys: LLMApiKeys


class EmbeddingConfig(BaseModel):
    """Embedding configuration."""
    model: str = "sentence-transformers/all-mpnet-base-v2"
    batch_size: int = 100
    dimensions: int = 768


class VectorStoreCollections(BaseModel):
    """Vector store collections."""
    datasets: str = "datasets_embeddings"
    documents: str = "document_embeddings"


class VectorStoreConfig(BaseModel):
    """Vector store configuration."""
    provider: str = "chromadb"
    host: str = "chromadb"
    port: int = 8000
    collections: VectorStoreCollections
    persist_directory: str = "/chroma/data"


class DatabaseConfig(BaseModel):
    """Database configuration."""
    url: str
    database: str = "datasets"


class RedisConfig(BaseModel):
    """Redis configuration."""
    url: str = "redis://redis:6379/0"
    host: str = "redis"
    port: int = 6379
    db: int = 0
    decode_responses: bool = True


class CeleryConfig(BaseModel):
    """Celery configuration."""
    broker_url: str = "redis://redis:6379/0"
    result_backend: str = "redis://redis:6379/1"
    task_serializer: str = "json"
    result_serializer: str = "json"
    accept_content: list = Field(default_factory=lambda: ["json"])
    timezone: str = "UTC"
    enable_utc: bool = True
    task_track_started: bool = True
    task_time_limit: int = 3600
    task_soft_time_limit: int = 3300


class MinIOBuckets(BaseModel):
    """MinIO buckets."""
    raw: str = "raw-data"
    curated: str = "curated-datasets"


class MinIOConfig(BaseModel):
    """MinIO configuration."""
    endpoint: str = "minio:9000"
    access_key: str = "minioadmin"
    secret_key: str = "minioadmin"
    secure: bool = False
    buckets: MinIOBuckets


class KaggleConfig(BaseModel):
    """Kaggle integration configuration."""
    username: str = ""
    key: str = ""
    max_datasets: int = 100


class GitHubConfig(BaseModel):
    """GitHub integration configuration."""
    token: str = ""
    search_topics: list = Field(default_factory=lambda: ["machine-learning", "dataset"])
    min_stars: int = 50


class HuggingFaceConfig(BaseModel):
    """HuggingFace integration configuration."""
    token: str = ""
    min_downloads: int = 100


class PapersWithCodeConfig(BaseModel):
    """Papers with Code integration configuration."""
    base_url: str = "https://paperswithcode.com"
    rate_limit: int = 10


class IntegrationsConfig(BaseModel):
    """Integrations configuration."""
    kaggle: KaggleConfig
    github: GitHubConfig
    huggingface: HuggingFaceConfig
    papers_with_code: PapersWithCodeConfig


class TrendScoreWeights(BaseModel):
    """Trend score weights."""
    downloads: float = 0.3
    stars: float = 0.2
    recent_activity: float = 0.25
    citations: float = 0.15
    growth_rate: float = 0.1


class TrendAnalysisAgentConfig(BaseModel):
    """Trend analysis agent configuration."""
    schedule_cron: str = "0 0 * * 0"
    top_n_datasets: int = 50
    platforms: list = Field(default_factory=lambda: ["kaggle", "github", "huggingface"])
    trend_score_weights: TrendScoreWeights = Field(default_factory=TrendScoreWeights)
    recency_decay_days: int = 90


class CatalogManagerAgentConfig(BaseModel):
    """Catalog manager agent configuration."""
    schedule_cron: str = "0 1 * * 0"
    auto_archive_threshold: float = 0.2
    version_control: bool = True
    min_description_length: int = 100
    max_tags: int = 10


class CleaningConfig(BaseModel):
    """Data cleaning configuration."""
    fuzzy_threshold: float = 0.85
    normalization: list = Field(
        default_factory=lambda: ["lowercase", "whitespace", "unicode"]
    )
    deduplication_method: str = "hash+similarity"


class QAConfig(BaseModel):
    """QA configuration."""
    sample_size: int = 100
    quality_threshold: int = 75
    confidence_threshold: float = 0.8
    stratified_sampling: bool = True
    statistical_tests: list = Field(
        default_factory=lambda: ["distribution", "outliers", "missing_values"]
    )


class ExportConfig(BaseModel):
    """Export configuration."""
    formats: list = Field(default_factory=lambda: ["csv", "json", "parquet"])
    include_metadata: bool = True
    generate_dataset_card: bool = True
    create_sample_notebook: bool = True


class DataCurationConfig(BaseModel):
    """Data curation configuration."""
    chunk_size: int = 1000
    max_file_size_mb: int = 500
    supported_formats: list = Field(
        default_factory=lambda: ["pdf", "csv", "xlsx", "json", "xml", "html"]
    )
    cleaning: CleaningConfig = Field(default_factory=CleaningConfig)
    qa: QAConfig = Field(default_factory=QAConfig)
    export: ExportConfig = Field(default_factory=ExportConfig)


class AgentsConfig(BaseModel):
    """Agents configuration."""
    trend_analysis: TrendAnalysisAgentConfig = Field(default_factory=TrendAnalysisAgentConfig)
    catalog_manager: CatalogManagerAgentConfig = Field(default_factory=CatalogManagerAgentConfig)
    data_curation: DataCurationConfig = Field(default_factory=DataCurationConfig)


class PrometheusConfig(BaseModel):
    """Prometheus configuration."""
    enabled: bool = True
    port: int = 9090
    metrics_path: str = "/metrics"


class GrafanaConfig(BaseModel):
    """Grafana configuration."""
    enabled: bool = True
    port: int = 3000


class FlowerConfig(BaseModel):
    """Flower configuration."""
    enabled: bool = True
    port: int = 5555


class MonitoringConfig(BaseModel):
    """Monitoring configuration."""
    prometheus: PrometheusConfig = Field(default_factory=PrometheusConfig)
    grafana: GrafanaConfig = Field(default_factory=GrafanaConfig)
    flower: FlowerConfig = Field(default_factory=FlowerConfig)


class LogFileConfig(BaseModel):
    """Log file configuration."""
    path: str = "logs/app.log"
    max_bytes: int = 10485760
    backup_count: int = 5


class LoggingConfig(BaseModel):
    """Logging configuration."""
    format: str = "json"
    level: str = "INFO"
    handlers: list = Field(default_factory=lambda: ["console", "file"])
    file: LogFileConfig = Field(default_factory=LogFileConfig)
    correlation_id: bool = True
    log_llm_prompts: bool = False
    log_llm_responses: bool = False


class CacheTTLConfig(BaseModel):
    """Cache TTL configuration."""
    api_responses: int = 300
    embeddings: int = 86400
    trend_data: int = 3600
    catalog: int = 1800


class CacheConfig(BaseModel):
    """Cache configuration."""
    enabled: bool = True
    ttl: CacheTTLConfig = Field(default_factory=CacheTTLConfig)
    max_size_mb: int = 500


class Config(BaseModel):
    """Main configuration."""
    app: AppConfig
    security: SecurityConfig
    llm: LLMConfig
    embedding: EmbeddingConfig
    vector_store: VectorStoreConfig
    database: DatabaseConfig
    redis: RedisConfig
    celery: CeleryConfig
    minio: MinIOConfig
    integrations: IntegrationsConfig
    agents: AgentsConfig
    monitoring: MonitoringConfig
    logging: LoggingConfig
    cache: CacheConfig


_config_instance: Optional[Config] = None


def load_config(config_path: Optional[Path] = None) -> Config:
    """Load configuration from YAML file."""
    global _config_instance
    
    if _config_instance is not None:
        return _config_instance
    
    # Determine config file path
    if config_path is None:
        environment = os.getenv("ENVIRONMENT", "development")
        base_path = Path(__file__).parent.parent / "config"
        
        # Try environment-specific config first
        env_config_path = base_path / f"{environment}.yaml"
        if env_config_path.exists():
            config_path = env_config_path
        else:
            config_path = base_path / "default.yaml"
    
    # Load YAML
    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)
    
    # Replace environment variables
    config_data = _replace_env_vars(config_data)
    
    # Create config instance
    _config_instance = Config(**config_data)
    
    return _config_instance


def _replace_env_vars(data: Any) -> Any:
    """Replace environment variable placeholders in config data."""
    if isinstance(data, dict):
        return {k: _replace_env_vars(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [_replace_env_vars(item) for item in data]
    elif isinstance(data, str) and data.startswith("${") and data.endswith("}"):
        # Format: ${VAR_NAME:default_value}
        var_spec = data[2:-1]
        if ":" in var_spec:
            var_name, default_value = var_spec.split(":", 1)
            return os.getenv(var_name, default_value)
        else:
            return os.getenv(var_spec, "")
    else:
        return data


def get_config() -> Config:
    """Get the current configuration instance."""
    if _config_instance is None:
        return load_config()
    return _config_instance


def reload_config(config_path: Optional[Path] = None) -> Config:
    """Reload configuration."""
    global _config_instance
    _config_instance = None
    return load_config(config_path)
