"""
Memory management: short-term (ChatHistory) and long-term (ChromaDB episodic).
"""

from typing import List, Dict
from datetime import datetime
from collections import deque


class ChatHistory:
    """In-process short-term memory for conversation turns."""

    def __init__(self, max_turns: int = 5):
        """Initialize chat history with max turns limit."""
        self.max_turns = max_turns
        self.history = deque(maxlen=max_turns)

    def add_message(self, role: str, content: str) -> None:
        """Add message to history."""
        self.history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def get_history(self) -> List[Dict]:
        """Get full conversation history."""
        return list(self.history)

    def get_context(self) -> str:
        """Get formatted context for LLM."""
        lines = []
        for msg in self.history:
            lines.append(f"{msg['role'].upper()}: {msg['content']}")
        return "\n".join(lines)

    def clear(self) -> None:
        """Clear conversation history."""
        self.history.clear()


class EpisodicMemory:
    """Long-term episodic memory for deal summaries in ChromaDB."""

    def __init__(self, vector_store, embeddings_service):
        """Initialize episodic memory with vector store."""
        self.vector_store = vector_store
        self.embeddings = embeddings_service
        self.memory_id_counter = 0

    def store_deal_summary(self, deal_name: str, account_name: str,
                          salesperson_id: str, summary: str) -> str:
        """Store a deal summary with metadata."""
        memory_id = f"episodic_{self.memory_id_counter}"
        self.memory_id_counter += 1

        embedding = self.embeddings.embed_text(summary)

        metadata = {
            "type": "deal_summary",
            "deal_name": deal_name,
            "account_name": account_name,
            "salesperson_id": salesperson_id,
            "created_at": datetime.now().isoformat()
        }

        self.vector_store.add_documents(
            documents=[{"text": summary}],
            ids=[memory_id],
            embeddings=[embedding],
            metadatas=[metadata]
        )

        return memory_id

    def retrieve_relevant_memories(self, query: str, salesperson_id: str,
                                   n_results: int = 3) -> List[Dict]:
        """Retrieve relevant deal memories for a salesperson."""
        query_embedding = self.embeddings.embed_text(query)
        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=n_results,
            salesperson_id=salesperson_id
        )

        # Format results
        memories = []
        if results and results['ids']:
            for i, id_ in enumerate(results['ids'][0]):
                memories.append({
                    "id": id_,
                    "content": results['documents'][0][i] if results['documents'] else "",
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if results['distances'] else 0
                })

        return memories
