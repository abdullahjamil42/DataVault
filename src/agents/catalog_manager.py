"""Catalog Manager Agent - Updates and maintains dataset catalog."""

from datetime import datetime
from typing import Any, Dict, List

from langchain_groq import ChatGroq

from src.api.models import Dataset
from src.utils import get_config, get_logger

logger = get_logger(__name__)


class CatalogManagerAgent:
    """Agent for managing the dataset catalog."""
    
    def __init__(self):
        self.config = get_config().agents.catalog_manager
        self.llm = ChatGroq(
            model=get_config().llm.model,
            temperature=0.5,
            groq_api_key=get_config().llm.api_keys.groq,
        )
        # Vector store disabled; using MongoDB catalog only
    
    async def update_catalog(self, datasets: List[Dict[str, Any]]) -> None:
        """Update catalog with new datasets."""
        logger.info("Updating catalog", count=len(datasets))
        
        enriched_datasets = []
        for dataset in datasets:
            enriched = await self._enrich_dataset(dataset)
            enriched_datasets.append(enriched)
        
        # Upsert into MongoDB catalog (by name + source)
        for d in enriched_datasets:
            existing = await Dataset.find_one({"name": d.get("name"), "source": d.get("source")})
            if existing:
                for k, v in d.items():
                    setattr(existing, k, v)
                await existing.save()
            else:
                await Dataset(**d).insert()
        
        logger.info("Catalog updated successfully")
    
    async def _enrich_dataset(self, dataset: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich dataset with AI-generated metadata."""
        # Generate description if missing
        if not dataset.get("description") or len(dataset.get("description", "")) < self.config.min_description_length:
            dataset["description"] = await self._generate_description(dataset)
        
        # Generate tags
        if not dataset.get("tags"):
            dataset["tags"] = await self._generate_tags(dataset)
        
        dataset["last_synced_at"] = datetime.utcnow()
        return dataset
    
    async def _generate_description(self, dataset: Dict[str, Any]) -> str:
        """Generate dataset description using LLM."""
        prompt = f"""Generate a clear, concise description for this dataset:
        
Name: {dataset.get('name')}
Source: {dataset.get('source')}
Domain: {dataset.get('domain', 'Unknown')}

Provide a 2-3 sentence description focusing on the dataset's purpose and contents."""
        
        description = self.llm.predict(prompt)
        return description.strip()
    
    async def _generate_tags(self, dataset: Dict[str, Any]) -> List[str]:
        """Generate relevant tags for the dataset."""
        prompt = f"""Generate {self.config.max_tags} relevant tags for this dataset:
        
Name: {dataset.get('name')}
Description: {dataset.get('description', '')}
Domain: {dataset.get('domain', 'Unknown')}

Return only the tags, comma-separated."""
        
        tags_str = self.llm.predict(prompt)
        tags = [tag.strip() for tag in tags_str.split(",")]
        return tags[:self.config.max_tags]
