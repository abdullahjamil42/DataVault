"""Scraper Agent - Ingests data from multiple sources."""

import io
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import pandas as pd
import pymupdf as fitz
import requests
from bs4 import BeautifulSoup

from src.utils import get_config, get_logger, retry_with_backoff

logger = get_logger(__name__)


class ScraperAgent:
    """Agent for scraping and ingesting data."""
    
    def __init__(self):
        self.config = get_config().agents.data_curation
    
    @retry_with_backoff(max_attempts=3)
    async def ingest(self, source_type: str, source_path: str, config: Dict = None) -> Dict[str, Any]:
        """Ingest data from source."""
        logger.info("Starting ingestion", source_type=source_type, source_path=source_path)
        
        if source_type == "pdf":
            return await self._ingest_pdf(source_path)
        elif source_type == "csv":
            return await self._ingest_csv(source_path)
        elif source_type == "xlsx":
            return await self._ingest_excel(source_path)
        elif source_type == "json":
            return await self._ingest_json(source_path)
        elif source_type == "url":
            return await self._ingest_url(source_path)
        else:
            raise ValueError(f"Unsupported source type: {source_type}")
    
    async def _ingest_pdf(self, path: str) -> Dict[str, Any]:
        """Ingest PDF document."""
        if path.startswith("http"):
            response = requests.get(path)
            pdf_bytes = io.BytesIO(response.content)
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        else:
            doc = fitz.open(path)
        
        text_data = []
        tables_data = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text_data.append({
                "page": page_num + 1,
                "text": page.get_text()
            })
        
        doc.close()
        
        return {
            "source_type": "pdf",
            "total_pages": len(doc),
            "text_data": text_data,
            "tables_data": tables_data,
        }
    
    async def _ingest_csv(self, path: str) -> Dict[str, Any]:
        """Ingest CSV file."""
        df = pd.read_csv(path)
        return {
            "source_type": "csv",
            "total_rows": len(df),
            "columns": list(df.columns),
            "data": df.to_dict(orient="records"),
        }
    
    async def _ingest_excel(self, path: str) -> Dict[str, Any]:
        """Ingest Excel file."""
        df = pd.read_excel(path)
        return {
            "source_type": "xlsx",
            "total_rows": len(df),
            "columns": list(df.columns),
            "data": df.to_dict(orient="records"),
        }
    
    async def _ingest_json(self, path: str) -> Dict[str, Any]:
        """Ingest JSON file."""
        if path.startswith("http"):
            response = requests.get(path)
            data = response.json()
        else:
            with open(path, 'r') as f:
                import json
                data = json.load(f)
        
        return {
            "source_type": "json",
            "data": data,
        }
    
    async def _ingest_url(self, url: str) -> Dict[str, Any]:
        """Ingest data from URL."""
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        text = soup.get_text()
        tables = []
        
        for table in soup.find_all('table'):
            df = pd.read_html(str(table))[0]
            tables.append(df.to_dict(orient="records"))
        
        return {
            "source_type": "url",
            "text": text,
            "tables": tables,
        }
