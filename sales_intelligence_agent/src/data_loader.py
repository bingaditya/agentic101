"""
Data loader: ingest D365 CRM export from CSV into ChromaDB.
"""

import csv
from typing import List, Tuple
from pathlib import Path


class CRMDataLoader:
    """Load and chunk D365 opportunity records from CSV."""

    def __init__(self, csv_path: str):
        """Initialize data loader with CSV path."""
        self.csv_path = Path(csv_path)
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV not found: {csv_path}")

    def load_records(self) -> List[dict]:
        """Load all records from CSV."""
        records = []
        with open(self.csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            records = list(reader)
        print(f"✅ Loaded {len(records)} CRM records from CSV")
        return records

    def chunk_record(self, record: dict) -> str:
        """
        Create a chunked text representation of a record.
        Each chunk represents a complete deal summary.
        """
        chunk = f"""
OPPORTUNITY: {record.get('opportunity_name', 'N/A')}
ACCOUNT: {record.get('account_name', 'N/A')}
SALESPERSON: {record.get('salesperson_name', 'N/A')}
STATUS: {record.get('status', 'N/A')}
VALUE: ${record.get('value', 'N/A')} {record.get('currency', 'USD')}
CLOSE DATE: {record.get('close_date', 'N/A')}

DESCRIPTION:
{record.get('description', 'N/A')}

BLOCKERS:
{record.get('blockers', 'None identified')}

NEXT STEPS:
{record.get('next_steps', 'TBD')}
"""
        return chunk.strip()

    def create_embeddings_data(self, records: List[dict],
                              embeddings_service) -> Tuple[List[dict], List[str], List]:
        """
        Create embeddings for all records.

        Returns:
            Tuple of (documents, ids, embeddings)
        """
        documents = []
        ids = []
        texts = []

        for i, record in enumerate(records):
            # Create chunk for this record
            text = self.chunk_record(record)
            texts.append(text)

            # Store metadata
            doc = {
                "text": text,
                "opportunity_id": record.get('opportunity_id'),
                "opportunity_name": record.get('opportunity_name')
            }
            documents.append(doc)
            ids.append(f"opp_{record.get('opportunity_id', str(i))}")

        # Generate embeddings
        print(f"Generating embeddings for {len(texts)} records...")
        embeddings = embeddings_service.embed_texts(texts)
        print(f"✅ Generated {len(embeddings)} embeddings")

        return documents, ids, embeddings

    def create_metadata(self, records: List[dict]) -> List[dict]:
        """Create metadata for ChromaDB storage."""
        metadatas = []
        for record in records:
            metadata = {
                "opportunity_id": record.get('opportunity_id'),
                "opportunity_name": record.get('opportunity_name'),
                "account_name": record.get('account_name'),
                "salesperson_id": record.get('salesperson_id'),
                "salesperson_name": record.get('salesperson_name'),
                "status": record.get('status'),
                "value": record.get('value'),
                "type": "crm_opportunity"
            }
            metadatas.append(metadata)

        return metadatas
