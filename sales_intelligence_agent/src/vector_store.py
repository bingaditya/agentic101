"""
Vector store management using ChromaDB for persistent semantic search.
"""

import os
import chromadb
from typing import List, Dict, Optional


class VectorStore:
    """ChromaDB wrapper for semantic search over CRM data."""

    def __init__(self, db_path: str = None, collection_name: str = "sales-memory"):
        """Initialize ChromaDB client and collection."""
        self.db_path = db_path or os.getenv('CHROMA_DB_PATH', './chromadb_data')
        self.collection_name = collection_name

        # Ensure db path exists
        os.makedirs(self.db_path, exist_ok=True)

        # Initialize persistent ChromaDB client (new API)
        self.client = chromadb.PersistentClient(path=self.db_path)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

        print(f"✅ ChromaDB initialized: {collection_name} at {self.db_path}")

    def add_documents(self, documents: List[Dict], ids: List[str],
                     embeddings: List[List[float]],
                     metadatas: List[Dict] = None) -> None:
        """Add documents with embeddings to ChromaDB."""
        if metadatas is None:
            metadatas = [{} for _ in documents]

        # Extract text content for storage
        texts = [doc.get('text', str(doc)) if isinstance(doc, dict) else str(doc)
                for doc in documents]

        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=texts
        )
        print(f"✅ Added {len(documents)} documents to ChromaDB")

    def search(self, query_embedding: List[float], n_results: int = 5,
              salesperson_id: str = None) -> Dict:
        """
        Semantic search with optional row-level filtering by salesperson_id.

        Args:
            query_embedding: Vector representation of query
            n_results: Number of results to return
            salesperson_id: Filter results to this salesperson only

        Returns:
            Dict with ids, distances, metadatas, documents
        """
        # Build where clause for row-level access
        where_clause = None
        if salesperson_id:
            where_clause = {"salesperson_id": {"$eq": salesperson_id}}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_clause,
            include=["distances", "metadatas", "documents", "embeddings"]
        )

        return results

    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection."""
        count = self.collection.count()
        return {
            "collection_name": self.collection_name,
            "document_count": count,
            "db_path": self.db_path
        }

    def delete_collection(self) -> None:
        """Delete the collection (careful!)."""
        self.client.delete_collection(name=self.collection_name)
        print(f"✅ Deleted collection: {self.collection_name}")
