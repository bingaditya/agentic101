"""
Sales Intelligence Agent - Main entry point.
Demonstrates RAG-grounded responses with ChromaDB + Grok AI.
"""

import os
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from vector_store import VectorStore
from embeddings import EmbeddingsService
from memory_manager import ChatHistory, EpisodicMemory
from grounding import RAGGrounding
from sales_agent import SalesIntelligenceAgent
from data_loader import CRMDataLoader


def setup_agent():
    """Initialize all components and return configured agent."""
    print("\n" + "="*70)
    print("🏢 SALES INTELLIGENCE AGENT - SETUP")
    print("="*70)

    # 1. Initialize vector store
    print("\n[1/6] Initializing ChromaDB vector store...")
    vector_store = VectorStore()

    # 2. Initialize embeddings
    print("\n[2/6] Loading embeddings model...")
    embeddings = EmbeddingsService()

    # 3. Load and ingest CRM data
    print("\n[3/6] Loading CRM data from CSV...")
    csv_path = Path(__file__).parent / "data" / "sample_crm_data.csv"
    loader = CRMDataLoader(str(csv_path))
    records = loader.load_records()

    # Create embeddings
    documents, ids, embeddings_list = loader.create_embeddings_data(records, embeddings)
    metadatas = loader.create_metadata(records)

    # Store in ChromaDB
    print("\n[4/6] Indexing CRM data into ChromaDB...")
    vector_store.add_documents(
        documents=documents,
        ids=ids,
        embeddings=embeddings_list,
        metadatas=metadatas
    )

    stats = vector_store.get_collection_stats()
    print(f"   ✅ ChromaDB stats: {json.dumps(stats, indent=2)}")

    # 4. Initialize memory components
    print("\n[5/6] Setting up memory management...")
    chat_history = ChatHistory(max_turns=5)
    episodic_memory = EpisodicMemory(vector_store, embeddings)

    # 5. Initialize grounding
    print("\n[6/6] Initializing RAG grounding...")
    grounding = RAGGrounding(episodic_memory, embeddings)

    # 6. Initialize agent
    print("\n✅ Initializing Sales Intelligence Agent...")
    agent = SalesIntelligenceAgent(chat_history, episodic_memory, grounding)

    return agent, vector_store


def demonstrate_grounding(agent):
    """Demonstrate RAG grounding with test queries."""
    print("\n" + "="*70)
    print("🔍 GROUNDING TEST: Query → Retrieve → Ground → Respond")
    print("="*70)

    # Test query: ask about blockers for a specific deal
    test_queries = [
        ("What were the blockers for the Contoso deal?", "SP001"),
        ("What are the next steps for the Fabrikam opportunity?", "SP002"),
        ("Tell me about Carol Martinez's open deals and their blockers", "SP003"),
    ]

    for query, salesperson_id in test_queries:
        print(f"\n{'─'*70}")
        print(f"🎯 SALESPERSON: {salesperson_id}")
        print(f"❓ QUERY: {query}")
        print(f"{'─'*70}")

        result = agent.process_query(
            query=query,
            salesperson_id=salesperson_id,
            use_grounding=True
        )

        # Display grounding information
        if result['grounding_result']:
            retrieved = result['grounding_result']['retrieved_documents']
            print(f"\n📚 RETRIEVED DOCUMENTS: {len(retrieved)}")
            for i, doc in enumerate(retrieved, 1):
                print(f"\n   [{i}] {doc['metadata'].get('deal_name', 'Unknown Deal')}")
                print(f"       Relevance: {(1 - doc['distance'])*100:.1f}%")

        # Display verification
        if result['verification']:
            verification = result['verification']
            print(f"\n✅ GROUNDING VERIFICATION:")
            print(f"   Grounded: {verification['is_grounded']}")
            print(f"   Confidence: {verification['confidence']*100:.1f}%")
            if verification['issues']:
                print(f"   Issues: {', '.join(verification['issues'])}")

        # Display response
        print(f"\n💬 RESPONSE:")
        print(f"   {result['response']}")


def demonstrate_comparison(agent):
    """Compare grounded vs ungrounded responses."""
    print("\n" + "="*70)
    print("📊 COMPARISON: Grounded vs Ungrounded Responses")
    print("="*70)

    query = "What are the main challenges for the Adventure Works deal?"
    salesperson_id = "SP003"

    print(f"\nQuery: {query}")
    print(f"Salesperson: {salesperson_id}\n")

    comparison = agent.compare_grounded_vs_ungrounded(query, salesperson_id)

    print("=" * 70)
    print("GROUNDED RESPONSE (with ChromaDB retrieval):")
    print("=" * 70)
    print(comparison['grounded_response']['response'])

    if comparison['grounded_response']['grounding_result']:
        retrieved = comparison['grounded_response']['grounding_result']['retrieved_documents']
        if retrieved:
            print(f"\n📄 Based on {len(retrieved)} retrieved CRM records")

    print("\n" + "=" * 70)
    print("UNGROUNDED RESPONSE (direct LLM, no retrieval):")
    print("=" * 70)
    print(comparison['ungrounded_response']['response'])
    print("\n(Note: Ungrounded response may contain fabricated details)")


def demonstrate_row_level_access(agent):
    """Show row-level access control by salesperson_id."""
    print("\n" + "="*70)
    print("🔐 ROW-LEVEL ACCESS CONTROL: Salesperson Isolation")
    print("="*70)

    salespeople = ["SP001", "SP002", "SP003"]
    query = "Show me all my deal opportunities and their status"

    for sp_id in salespeople:
        print(f"\n{'─'*70}")
        print(f"📋 Querying for Salesperson: {sp_id}")
        print(f"{'─'*70}")

        result = agent.process_query(query, sp_id, use_grounding=True)

        if result['grounding_result']:
            retrieved = result['grounding_result']['retrieved_documents']
            print(f"✅ Retrieved {len(retrieved)} deals:")
            for doc in retrieved:
                sp_name = doc['metadata'].get('salesperson_name', 'Unknown')
                deal_name = doc['metadata'].get('deal_name', 'Unknown')
                print(f"   • {deal_name} (Salesperson: {sp_name})")

        print(f"\nAgent Response:\n{result['response']}")


def main():
    """Main execution."""
    try:
        # Setup
        agent, vector_store = setup_agent()

        # Demonstrations
        demonstrate_grounding(agent)
        demonstrate_comparison(agent)
        demonstrate_row_level_access(agent)

        # Save summary
        print("\n" + "="*70)
        print("✅ ASSIGNMENT COMPLETE")
        print("="*70)
        print("""
Key Components Demonstrated:
1. ✅ ChromaDB vector store for semantic search (free, local, persistent)
2. ✅ HuggingFace embeddings (free, runs locally)
3. ✅ Short-term memory (ChatHistory - last 5 turns)
4. ✅ Long-term episodic memory (ChromaDB deal summaries)
5. ✅ RAG grounding (retrieve → ground → respond)
6. ✅ Row-level access control (filter by salesperson_id)
7. ✅ Grounded vs ungrounded comparison
8. ✅ Grok AI LLM integration

All features working on 100% FREE STACK!
        """)

        # ChromaDB persists automatically with new API

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
