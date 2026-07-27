"""
STEP 2-4: Chunking, Hybrid RAG with BM25 + Vector Search, and Re-ranking
Uses LlamaIndex, ChromaDB, HuggingFace embeddings, and SentenceTransformer re-ranking
"""
from pathlib import Path
from typing import List, Dict, Any
import logging

from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core.retrievers import QueryFusionRetriever, BM25Retriever
from sentence_transformers import CrossEncoder
import chromadb

from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LegalRAGPipeline:
    """Hybrid RAG pipeline for legal document review"""

    def __init__(self):
        self.embedding_model = HuggingFaceEmbedding(model_name=settings.embedding_model)
        self.rerank_model = CrossEncoder(settings.rerank_model)
        self.chroma_client = chromadb.PersistentClient(path=str(settings.chroma_db_path))
        self.index = None
        self.documents = None

    def load_and_chunk_documents(self) -> List[Document]:
        """
        STEP 2: Load PDFs and chunk with SentenceSplitter
        - 512 token chunks, 20% overlap
        """
        logger.info(f"Loading documents from {settings.data_dir}...")

        reader = SimpleDirectoryReader(input_dir=str(settings.data_dir))
        documents = reader.load_data()

        logger.info(f"Loaded {len(documents)} documents")

        # Chunk with 512 tokens and 20% overlap
        splitter = SentenceSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=int(settings.chunk_size * settings.chunk_overlap),
        )

        self.documents = splitter.get_nodes_from_documents(documents)
        logger.info(f"Created {len(self.documents)} chunks")

        return self.documents

    def build_vector_index(self) -> VectorStoreIndex:
        """
        STEP 3: Build ChromaDB + Vector Index
        Creates semantic search index using local HuggingFace embeddings
        """
        logger.info("Building vector index with ChromaDB...")

        vector_store = ChromaVectorStore(client=self.chroma_client)
        self.index = VectorStoreIndex.from_documents(
            self.documents, vector_store=vector_store, embed_model=self.embedding_model
        )

        logger.info("Vector index built successfully")
        return self.index

    def create_hybrid_retriever(self):
        """
        STEP 3: Hybrid RAG - Combine BM25 (keyword) + Vector (semantic)
        Uses QueryFusionRetriever to fuse results
        """
        logger.info("Creating hybrid retriever (BM25 + Vector)...")

        vector_retriever = self.index.as_retriever(similarity_top_k=5)
        bm25_retriever = BM25Retriever.from_defaults(docstore=self.index.docstore)

        # Fusion retriever combines keyword + semantic search
        self.hybrid_retriever = QueryFusionRetriever(
            retrievers=[vector_retriever, bm25_retriever], similarity_top_k=5
        )

        logger.info("Hybrid retriever ready")
        return self.hybrid_retriever

    def rerank_results(self, query: str, retrieved_nodes: List) -> List[Dict[str, Any]]:
        """
        STEP 4: Re-ranking with SentenceTransformer cross-encoder
        Surfaces most relevant clauses for legal review
        """
        logger.info("Re-ranking results with cross-encoder...")

        if not retrieved_nodes:
            return []

        # Prepare texts for re-ranking
        texts = [node.get_content() for node in retrieved_nodes]

        # Score with cross-encoder
        scores = self.rerank_model.predict([[query, text] for text in texts])

        # Combine nodes with scores and sort
        ranked_results = [
            {"node": node, "text": text, "score": float(score)}
            for node, text, score in zip(retrieved_nodes, texts, scores)
        ]

        ranked_results.sort(key=lambda x: x["score"], reverse=True)
        logger.info(f"Re-ranked {len(ranked_results)} results")

        return ranked_results

    def review_document(self, query: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Full pipeline: retrieve + rerank
        Returns top-k most relevant clauses for legal review
        """
        logger.info(f"Reviewing document for query: {query}")

        # Retrieve with hybrid search
        retrieved_nodes = self.hybrid_retriever.retrieve(query)

        # Re-rank results
        ranked = self.rerank_results(query, retrieved_nodes)

        # Format results
        review_results = {
            "query": query,
            "total_results": len(ranked),
            "top_k_results": ranked[:top_k],
            "insights": self._extract_insights(ranked[:top_k], query),
        }

        return review_results

    def _extract_insights(self, ranked_results: List, query: str) -> Dict[str, Any]:
        """Extract key legal insights from ranked results"""
        insights = {
            "relevant_clauses": [
                {
                    "text": r["text"][:200] + "...",
                    "confidence": r["score"],
                }
                for r in ranked_results
            ],
            "key_terms_found": self._extract_legal_terms(ranked_results),
            "risk_areas": self._identify_risk_areas(ranked_results),
        }
        return insights

    def _extract_legal_terms(self, results: List) -> List[str]:
        """Extract important legal terms from results"""
        legal_terms = [
            "indemnity",
            "force majeure",
            "liability",
            "confidentiality",
            "termination",
            "severance",
            "damages",
        ]
        found_terms = []

        for result in results:
            text_lower = result["text"].lower()
            for term in legal_terms:
                if term in text_lower and term not in found_terms:
                    found_terms.append(term)

        return found_terms

    def _identify_risk_areas(self, results: List) -> List[str]:
        """Identify potential risk areas in documents"""
        risk_keywords = {
            "unlimited": "Unlimited liability exposure",
            "indemnify": "Indemnification obligations",
            "force majeure": "Force majeure implications",
            "termination": "Termination rights and notice",
            "breach": "Breach conditions and remedies",
        }

        risks = []
        for result in results:
            text_lower = result["text"].lower()
            for keyword, risk_desc in risk_keywords.items():
                if keyword in text_lower and risk_desc not in risks:
                    risks.append(risk_desc)

        return risks


def initialize_rag_pipeline() -> LegalRAGPipeline:
    """Initialize RAG pipeline"""
    pipeline = LegalRAGPipeline()
    pipeline.load_and_chunk_documents()
    pipeline.build_vector_index()
    pipeline.create_hybrid_retriever()
    return pipeline


if __name__ == "__main__":
    pipeline = initialize_rag_pipeline()
    print("RAG Pipeline initialized successfully")
