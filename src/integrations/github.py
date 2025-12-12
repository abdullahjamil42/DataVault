"""GitHub API integration."""

from typing import List, Dict, Any

from src.utils import get_config, get_logger, retry_with_backoff

logger = get_logger(__name__)


class GitHubClient:
    """GitHub API client."""
    
    def __init__(self):
        self.config = get_config().integrations.github
        self.client = None
        self._initialized = False
    
    def _ensure_client(self):
        """Lazy initialization of GitHub client."""
        if not self._initialized:
            try:
                from github import Github
                self.client = Github(self.config.token) if self.config.token else Github()
                self._initialized = True
                logger.info("GitHub client initialized successfully")
            except Exception as e:
                logger.warning(f"GitHub client initialization failed: {e}. GitHub integration will not be available.")
                self._initialized = False
    
    @retry_with_backoff(max_attempts=3)
    def get_trending_datasets(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get trending dataset repositories from GitHub."""
        self._ensure_client()
        
        if not self._initialized or self.client is None:
            logger.warning("GitHub client not available, returning empty list")
            return []
        
        try:
            query = " ".join([f"topic:{topic}" for topic in self.config.search_topics])
            query += f" stars:>={self.config.min_stars}"
            
            repos = self.client.search_repositories(
                query=query,
                sort="stars",
                order="desc"
            )[:limit]
            
            return [
                {
                    "name": repo.full_name,
                    "source": "github",
                    "url": repo.html_url,
                    "description": repo.description,
                    "stars": repo.stargazers_count,
                    "forks": repo.forks_count,
                    "last_updated": repo.updated_at,
                }
                for repo in repos
            ]
        except Exception as e:
            logger.error("Failed to fetch GitHub datasets", error=str(e))
            return []
