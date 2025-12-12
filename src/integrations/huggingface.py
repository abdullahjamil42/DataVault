"""HuggingFace API integration."""

from typing import List, Dict, Any
from huggingface_hub import HfApi

from src.utils import get_config, get_logger, retry_with_backoff

logger = get_logger(__name__)


class HuggingFaceClient:
    """HuggingFace API client."""
    
    def __init__(self):
        self.config = get_config().integrations.huggingface
        self.api = HfApi(token=self.config.token if self.config.token else None)
    
    @retry_with_backoff(max_attempts=3)
    def get_trending_datasets(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get trending datasets from HuggingFace."""
        try:
            datasets = self.api.list_datasets(
                sort="downloads",
                direction=-1,
                limit=limit
            )
            
            return [
                {
                    "name": ds.id,
                    "source": "huggingface",
                    "url": f"https://huggingface.co/datasets/{ds.id}",
                    "downloads": getattr(ds, 'downloads', 0),
                    "likes": getattr(ds, 'likes', 0),
                    "last_updated": getattr(ds, 'lastModified', None),
                }
                for ds in datasets
            ]
        except Exception as e:
            logger.error("Failed to fetch HuggingFace datasets", error=str(e))
            return []
