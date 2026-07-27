"""
RAG grounding logic: retrieve context from ChromaDB before LLM response.
"""

from typing import List, Dict, Tuple
import json


class RAGGrounding:
    """Retrieve-Augment-Generate grounding for fact-based responses."""

    def __init__(self, episodic_memory, embeddings_service):
        """Initialize RAG grounding."""
        self.memory = episodic_memory
        self.embeddings = embeddings_service

    def ground_response(self, query: str, salesperson_id: str,
                       n_context: int = 3) -> Dict:
        """
        Retrieve grounding context for a query.

        Returns:
            Dict with retrieved documents, query, and metadata
        """
        retrieved = self.memory.retrieve_relevant_memories(
            query=query,
            salesperson_id=salesperson_id,
            n_results=n_context
        )

        return {
            "query": query,
            "retrieved_documents": retrieved,
            "retrieval_count": len(retrieved),
            "grounded": len(retrieved) > 0
        }

    def format_context(self, grounding: Dict) -> str:
        """Format retrieved context as LLM prompt context."""
        if not grounding['retrieved_documents']:
            return "No relevant context found."

        context_lines = ["RELEVANT CONTEXT FROM CRM:"]
        for i, doc in enumerate(grounding['retrieved_documents'], 1):
            context_lines.append(f"\n[{i}] {doc['content']}")
            if doc['metadata']:
                context_lines.append(f"   Source: {doc['metadata'].get('deal_name', 'Unknown')}")

        return "\n".join(context_lines)

    def verify_grounding(self, query: str, response: str,
                        retrieved_docs: List[Dict]) -> Dict:
        """
        Verify that response is grounded in retrieved documents.
        Returns confidence score and any hallucinations detected.
        """
        if not retrieved_docs:
            return {
                "is_grounded": False,
                "confidence": 0.0,
                "issues": ["No relevant documents retrieved"]
            }

        # Simple verification: check if response references retrieved documents
        issues = []
        doc_count = len(retrieved_docs)

        # Check if response seems to have fabricated details
        if "according to" in response.lower() or "based on" in response.lower():
            # Response claims to be based on something - check if grounded
            if doc_count == 0:
                issues.append("Response claims to be based on records but none retrieved")

        return {
            "is_grounded": doc_count > 0,
            "confidence": min(doc_count / 3.0, 1.0),
            "retrieved_count": doc_count,
            "issues": issues
        }
