"""Basic trend analysis using Kaggle and GitHub APIs."""

import os
from datetime import datetime, timedelta
from typing import Any, Dict, List

import requests

from src.api.models import Dataset
from src.utils.logging import get_logger

logger = get_logger(__name__)


class BasicTrendAnalyzer:
    """Simple trend analyzer using public APIs."""
    
    def __init__(self):
        self.kaggle_username = os.getenv("KAGGLE_USERNAME")
        self.kaggle_key = os.getenv("KAGGLE_KEY")
        self.github_token = os.getenv("GITHUB_TOKEN")
    
    async def analyze_kaggle_datasets(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch trending datasets from Kaggle."""
        try:
            if not self.kaggle_username or not self.kaggle_key:
                logger.warning("Kaggle credentials not configured")
                return []
            
            # Kaggle API doesn't have a direct trending endpoint
            # We'll use the list datasets and sort by votes/downloads
            url = "https://www.kaggle.com/api/v1/datasets/list"
            params = {
                "sort_by": "hottest",
                "page": 1,
                "max_size": limit
            }
            
            response = requests.get(
                url,
                auth=(self.kaggle_username, self.kaggle_key),
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                datasets = response.json()
                results = []
                
                for ds in datasets:
                    results.append({
                        "name": ds.get("title", ""),
                        "description": ds.get("subtitle", ""),
                        "source": "kaggle",
                        "source_url": f"https://www.kaggle.com/{ds.get('ref', '')}",
                        "download_count": ds.get("downloadCount", 0),
                        "star_count": ds.get("voteCount", 0),
                        "tags": ds.get("tags", []),
                        "trend_score": self._calculate_trend_score(
                            downloads=ds.get("downloadCount", 0),
                            stars=ds.get("voteCount", 0),
                            updated=ds.get("lastUpdated", "")
                        ),
                        "last_synced_at": datetime.utcnow(),
                    })
                
                logger.info(f"Fetched {len(results)} Kaggle datasets")
                return results
            else:
                logger.error(f"Kaggle API error: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Failed to fetch Kaggle datasets: {e}")
            return []
    
    async def analyze_github_datasets(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch trending dataset repositories from GitHub."""
        try:
            # Search for dataset repos sorted by stars
            url = "https://api.github.com/search/repositories"
            params = {
                "q": "dataset in:name,description,topics",
                "sort": "stars",
                "order": "desc",
                "per_page": limit
            }
            
            headers = {}
            if self.github_token:
                headers["Authorization"] = f"token {self.github_token}"
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for repo in data.get("items", []):
                    results.append({
                        "name": repo.get("name", ""),
                        "description": repo.get("description", ""),
                        "source": "github",
                        "source_url": repo.get("html_url", ""),
                        "star_count": repo.get("stargazers_count", 0),
                        "fork_count": repo.get("forks_count", 0),
                        "tags": repo.get("topics", []),
                        "trend_score": self._calculate_trend_score(
                            stars=repo.get("stargazers_count", 0),
                            forks=repo.get("forks_count", 0),
                            updated=repo.get("updated_at", "")
                        ),
                        "last_synced_at": datetime.utcnow(),
                    })
                
                logger.info(f"Fetched {len(results)} GitHub datasets")
                return results
            else:
                logger.error(f"GitHub API error: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Failed to fetch GitHub datasets: {e}")
            return []
    
    async def save_trending_datasets(self, datasets: List[Dict[str, Any]]) -> int:
        """Save or update trending datasets in database."""
        saved_count = 0
        
        for ds_data in datasets:
            try:
                # Check if dataset exists
                existing = await Dataset.find_one(
                    Dataset.name == ds_data["name"],
                    Dataset.source == ds_data["source"]
                )
                
                if existing:
                    # Update existing
                    for key, value in ds_data.items():
                        if key != "name" and key != "source":
                            setattr(existing, key, value)
                    existing.updated_at = datetime.utcnow()
                    await existing.save()
                    logger.info(f"Updated dataset: {ds_data['name']}")
                else:
                    # Create new
                    dataset = Dataset(**ds_data)
                    await dataset.insert()
                    logger.info(f"Created dataset: {ds_data['name']}")
                
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Failed to save dataset {ds_data.get('name', 'unknown')}: {e}")
        
        return saved_count
    
    def _calculate_trend_score(
        self,
        downloads: int = 0,
        stars: int = 0,
        forks: int = 0,
        updated: str = ""
    ) -> float:
        """Calculate composite trend score."""
        # Base score from engagement metrics
        score = (downloads * 0.001) + (stars * 0.1) + (forks * 0.05)
        
        # Recency bonus (datasets updated in last 30 days get boost)
        if updated:
            try:
                updated_date = datetime.fromisoformat(updated.replace("Z", "+00:00"))
                days_ago = (datetime.utcnow() - updated_date.replace(tzinfo=None)).days
                if days_ago < 30:
                    score *= 1.5
                elif days_ago < 90:
                    score *= 1.2
            except:
                pass
        
        # Normalize to 0-100 range
        return min(100.0, score)


async def run_trend_analysis():
    """Run trend analysis and update database."""
    analyzer = BasicTrendAnalyzer()
    
    # Fetch from multiple sources
    kaggle_datasets = await analyzer.analyze_kaggle_datasets(limit=10)
    github_datasets = await analyzer.analyze_github_datasets(limit=10)
    
    # Combine results
    all_datasets = kaggle_datasets + github_datasets
    
    # Save to database
    saved_count = await analyzer.save_trending_datasets(all_datasets)
    
    logger.info(f"Trend analysis completed: {saved_count} datasets saved")
    
    return {
        "datasets_analyzed": len(all_datasets),
        "datasets_saved": saved_count,
        "sources": ["kaggle", "github"]
    }
