"""Export Agent - Exports curated datasets."""

import json
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from src.utils import get_config, get_logger

logger = get_logger(__name__)


class ExportAgent:
    """Agent for exporting datasets."""
    
    def __init__(self):
        self.config = get_config().agents.data_curation.export
    
    async def export(self, data: Dict[str, Any], output_path: str, formats: List[str] = None) -> Dict[str, str]:
        """Export data to multiple formats."""
        logger.info("Exporting dataset", output_path=output_path)
        
        formats = formats or self.config.formats
        exported_files = {}
        
        if "data" in data:
            df = pd.DataFrame(data["data"])
            
            base_path = Path(output_path)
            base_path.parent.mkdir(parents=True, exist_ok=True)
            
            if "csv" in formats:
                csv_path = base_path.with_suffix(".csv")
                df.to_csv(csv_path, index=False)
                exported_files["csv"] = str(csv_path)
            
            if "json" in formats:
                json_path = base_path.with_suffix(".json")
                df.to_json(json_path, orient="records", indent=2)
                exported_files["json"] = str(json_path)
            
            if "parquet" in formats:
                parquet_path = base_path.with_suffix(".parquet")
                df.to_parquet(parquet_path, index=False)
                exported_files["parquet"] = str(parquet_path)
            
            # Generate dataset card
            if self.config.generate_dataset_card:
                card_path = base_path.parent / "README.md"
                self._generate_dataset_card(data, df, card_path)
                exported_files["readme"] = str(card_path)
        
        return exported_files
    
    def _generate_dataset_card(self, data: Dict, df: pd.DataFrame, path: Path) -> None:
        """Generate dataset card (README)."""
        card = f"""# Dataset Card

## Dataset Description
- **Total Rows**: {len(df)}
- **Columns**: {len(df.columns)}
- **Source**: {data.get('source_type', 'Unknown')}

## Schema
{df.dtypes.to_markdown()}

## Statistics
{df.describe().to_markdown()}

## Usage
```python
import pandas as pd
df = pd.read_csv('dataset.csv')
```
"""
        path.write_text(card)
