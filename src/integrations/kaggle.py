"""Kaggle API integration."""

from typing import List, Dict, Any

from src.utils import get_config, get_logger, retry_with_backoff

logger = get_logger(__name__)


class KaggleClient:
    """Kaggle API client."""
    
    def __init__(self):
        self.config = get_config().integrations.kaggle
        self.api = None
        self._authenticated = False
    
    def _ensure_authenticated(self):
        """Lazy authentication for Kaggle API."""
        if not self._authenticated:
            try:
                from kaggle import api
                self.api = api
                self.api.authenticate()
                self._authenticated = True
                logger.info("Kaggle API authenticated successfully")
            except Exception as e:
                logger.warning(f"Kaggle API authentication failed: {e}. Kaggle integration will not be available.")
                self._authenticated = False
    
    @retry_with_backoff(max_attempts=3)
    def get_trending_datasets(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get trending datasets from Kaggle."""
        self._ensure_authenticated()
        
        if not self._authenticated or self.api is None:
            logger.warning("Kaggle API not available, returning empty list")
            return []
        
        try:
            datasets = self.api.dataset_list(
                sort_by="hottest",
                page_size=min(limit, self.config.max_datasets)
            )
            
            return [
                {
                    "name": ds.ref,
                    "source": "kaggle",
                    "url": f"https://www.kaggle.com/datasets/{ds.ref}",
                    "title": ds.title,
                    "downloads": ds.downloadCount,
                    "votes": ds.voteCount,
                    "last_updated": ds.lastUpdated,
                }
                for ds in datasets
            ]
        except Exception as e:
            logger.error("Failed to fetch Kaggle datasets", error=str(e))
            return []
