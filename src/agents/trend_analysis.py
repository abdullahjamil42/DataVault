"""Trend Discovery Agent - Monitors dataset popularity across platforms."""

from datetime import datetime, timedelta
from typing import Any, Dict, List

from langchain.agents import AgentExecutor, create_react_agent
from langchain_groq import ChatGroq
from langchain.tools import Tool

from src.integrations.github import GitHubClient
from src.integrations.huggingface import HuggingFaceClient
from src.integrations.kaggle import KaggleClient
from src.utils import get_config, get_logger

logger = get_logger(__name__)


class TrendDiscoveryAgent:
    """Agent for discovering trending datasets."""
    
    def __init__(self):
        self.config = get_config().agents.trend_analysis
        self.llm = ChatGroq(
            model=get_config().llm.model,
            groq_api_key=get_config().api_keys.groq,
            temperature=0.3,
        )
        
        # Initialize platform clients
        self.kaggle_client = KaggleClient()
        self.github_client = GitHubClient()
        self.huggingface_client = HuggingFaceClient()
    
    def analyze_trends(self) -> Dict[str, Any]:
        """Run trend analysis across all platforms."""
        logger.info("Starting trend analysis")
        
        all_datasets = []
        
        # Fetch from each platform
        if "kaggle" in self.config.platforms:
            kaggle_datasets = self.kaggle_client.get_trending_datasets(
                limit=self.config.top_n_datasets
            )
            all_datasets.extend(kaggle_datasets)
        
        if "github" in self.config.platforms:
            github_datasets = self.github_client.get_trending_datasets(
                limit=self.config.top_n_datasets
            )
            all_datasets.extend(github_datasets)
        
        if "huggingface" in self.config.platforms:
            hf_datasets = self.huggingface_client.get_trending_datasets(
                limit=self.config.top_n_datasets
            )
            all_datasets.extend(hf_datasets)
        
        # Calculate trend scores
        scored_datasets = self._calculate_trend_scores(all_datasets)
        
        # Sort and get top N
        top_datasets = sorted(
            scored_datasets,
            key=lambda x: x["trend_score"],
            reverse=True
        )[:self.config.top_n_datasets]
        
        return {
            "report_date": datetime.utcnow(),
            "top_datasets": top_datasets,
            "total_analyzed": len(all_datasets),
            "platforms": self.config.platforms,
        }
    
    def _calculate_trend_score(self, dataset: Dict[str, Any]) -> float:
        """Calculate trend score for a dataset."""
        weights = self.config.trend_score_weights
        
        score = 0.0
        score += (dataset.get("downloads", 0) / 10000) * weights.downloads
        score += (dataset.get("stars", 0) / 100) * weights.stars
        score += (dataset.get("citations", 0) / 10) * weights.citations
        
        # Recency factor
        days_old = (datetime.utcnow() - dataset.get("last_updated", datetime.utcnow())).days
        recency_factor = max(0, 1 - (days_old / self.config.recency_decay_days))
        score += recency_factor * weights.recent_activity
        
        return min(score, 100.0)
    
    def _calculate_trend_scores(self, datasets: List[Dict]) -> List[Dict]:
        """Calculate trend scores for all datasets."""
        for dataset in datasets:
            dataset["trend_score"] = self._calculate_trend_score(dataset)
        return datasets
