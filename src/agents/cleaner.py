"""Cleaner Agent - Cleans and preprocesses data."""

import hashlib
import re
from typing import Any, Dict, List

import pandas as pd
from langchain_groq import ChatGroq

from src.utils import get_config, get_logger

logger = get_logger(__name__)


class CleanerAgent:
    """Agent for data cleaning and preprocessing."""
    
    def __init__(self):
        self.config = get_config().agents.data_curation.cleaning
        self.llm = ChatGroq(model=get_config().llm.model, groq_api_key=get_config().api_keys.groq, temperature=0.3)
    
    async def clean(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean the ingested data."""
        logger.info("Starting data cleaning")
        
        if "data" in data and isinstance(data["data"], list):
            df = pd.DataFrame(data["data"])
            
            # Remove duplicates
            df = self._remove_duplicates(df)
            
            # Normalize text columns
            df = self._normalize_text(df)
            
            # Handle missing values
            df = self._handle_missing_values(df)
            
            cleaned_data = df.to_dict(orient="records")
            
            return {
                "source_type": data.get("source_type"),
                "total_rows": len(cleaned_data),
                "columns": list(df.columns),
                "data": cleaned_data,
                "cleaning_stats": {
                    "duplicates_removed": len(data["data"]) - len(cleaned_data),
                    "missing_values_handled": True,
                },
            }
        
        return data
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate rows."""
        return df.drop_duplicates()
    
    def _normalize_text(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize text columns."""
        for col in df.select_dtypes(include=['object']).columns:
            if "lowercase" in self.config.normalization:
                df[col] = df[col].str.lower()
            
            if "whitespace" in self.config.normalization:
                df[col] = df[col].str.strip()
                df[col] = df[col].str.replace(r'\s+', ' ', regex=True)
        
        return df
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values."""
        # Simple strategy: drop rows with too many missing values
        threshold = 0.5
        df = df.dropna(thresh=int(threshold * len(df.columns)))
        return df
