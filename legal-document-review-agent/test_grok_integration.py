"""
Test script to verify Grok API integration
Run this to confirm your API key works correctly
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from config import settings
from data_prep import download_sample_contracts
from rag_pipeline import initialize_rag_pipeline
from legal_agent import GrokLegalReviewAgent, GROK_MODELS


def test_grok_api():
    """Test Groq API integration"""
    print("=" * 70)
    print("GROQ API INTEGRATION TEST")
    print("=" * 70)

    # Check API key
    api_key = settings.xai_api_key
    if not api_key:
        print("\n❌ ERROR: No XAI_API_KEY found in environment")
        print("   Please add it to .env file: XAI_API_KEY=gsk_...")
        return False

    print(f"\n✓ API Key found (length: {len(api_key)} chars)")
    print(f"  Key starts with: {api_key[:20]}...")

    # Initialize RAG pipeline
    print("\n[Step 1] Initializing RAG Pipeline...")
    try:
        download_sample_contracts()
        pipeline = initialize_rag_pipeline()
        print("✓ RAG Pipeline ready")
    except Exception as e:
        print(f"❌ Error initializing RAG: {e}")
        return False

    # Test each Groq model
    print("\n[Step 2] Testing Groq Models...")
    print(f"\nAvailable models:")
    for name, model_id in GROK_MODELS.items():
        print(f"  • {name:15} → {model_id}")

    # Test with recommended model
    test_query = "What are the key liability clauses in legal contracts?"

    print(f"\n[Step 3] Testing with 'llama-70b' model...")
    print(f"Query: {test_query}\n")

    try:
        agent = GrokLegalReviewAgent(
            pipeline, grok_api_key=api_key, model="llama-70b"
        )

        print("Calling Groq API... (this may take 5-10 seconds)")
        analysis = agent.generate_legal_analysis(test_query, {})

        print("\n✓ SUCCESS! Groq API is working!\n")
        print("Analysis Results:")
        print("-" * 70)

        if "legal_analysis" in analysis:
            legal = analysis["legal_analysis"]

            if "summary" in legal:
                print(f"Summary: {legal['summary'][:200]}...")

            if "risk_assessment" in legal:
                risk = legal["risk_assessment"]
                print(f"\nRisk Level: {risk.get('risk_level', 'N/A')}")
                if risk.get("critical_issues"):
                    print(f"Critical Issues: {', '.join(risk['critical_issues'][:2])}")

            if "recommendations" in legal:
                print(f"\nRecommendations:")
                for rec in legal["recommendations"][:2]:
                    print(f"  • {rec}")

            if "grok_analysis" in legal and legal["grok_analysis"]:
                print(f"\nGroq Analysis:")
                grok_text = legal["grok_analysis"]
                print(f"  {grok_text[:300]}...")

        print("\n" + "=" * 70)
        print("✓ GROQ INTEGRATION TEST PASSED!")
        print("=" * 70)
        print(f"\nModel used: {analysis.get('model_used', 'unknown')}")
        print("You can now run: python src/main.py")

        return True

    except Exception as e:
        print(f"\n❌ ERROR during Groq API call: {e}")
        print("\nPossible solutions:")
        print("  1. Verify XAI_API_KEY is correct in .env file (should start with 'gsk_')")
        print("  2. Check your internet connection")
        print("  3. Ensure your API key has not been revoked")
        print("  4. Check rate limits at console.groq.com")
        print(f"\nError details: {str(e)}")
        return False


def test_demo_mode():
    """Test agent in demo mode (without API key)"""
    print("\n" + "=" * 70)
    print("DEMO MODE TEST (No API Key)")
    print("=" * 70)

    print("\nInitializing RAG Pipeline...")
    try:
        download_sample_contracts()
        pipeline = initialize_rag_pipeline()
        print("✓ RAG Pipeline ready")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

    print("\nInitializing agent in DEMO mode (no API key)...")
    agent = GrokLegalReviewAgent(pipeline, grok_api_key=None, model="llama-70b")

    test_query = "Identify liability clauses"
    print(f"Query: {test_query}\n")

    try:
        analysis = agent.generate_legal_analysis(test_query, {})
        print("✓ Demo mode working!\n")
        print("This shows fallback analysis structure.")
        print("To enable real Groq analysis, add XAI_API_KEY to .env\n")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Test Grok API integration"
    )
    parser.add_argument(
        "--demo-only",
        action="store_true",
        help="Test demo mode only (skip API call)"
    )

    args = parser.parse_args()

    if args.demo_only:
        success = test_demo_mode()
    else:
        success = test_grok_api()
        if not success:
            print("\n💡 Tip: Run with --demo-only to test without API key")

    sys.exit(0 if success else 1)
