"""
Embeddings generation using HuggingFace sentence-transformers (free, local).
"""

import os
from typing import List
from sentence_transformers import SentenceTransformer


class EmbeddingsService:
    """Generate embeddings using local HuggingFace models."""

    def __init__(self, model_name: str = None):
        """Initialize embeddings model."""
        self.model_name = model_name or os.getenv(
            'EMBEDDINGS_MODEL',
            'sentence-transformers/all-MiniLM-L6-v2'
        )
        print(f"Loading embeddings model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        print(f"✅ Embeddings model loaded")

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return embeddings.tolist()

    def similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts."""
        from sentence_transformers.util import cos_sim
        emb1 = self.model.encode(text1, convert_to_tensor=True)
        emb2 = self.model.encode(text2, convert_to_tensor=True)
        similarity = cos_sim(emb1, emb2)
        return similarity.item()
