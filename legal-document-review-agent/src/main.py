"""
Main entry point for Legal Document Review Agent
Orchestrates all 5 steps: data prep -> chunking -> hybrid RAG -> re-ranking -> Grok analysis + ROI
"""
import json
import logging
from pathlib import Path
from typing import Dict, Any

from config import settings
from data_prep import download_sample_contracts
from rag_pipeline import initialize_rag_pipeline
from legal_agent import GrokLegalReviewAgent, ReviewMetricsConfig

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def run_legal_review_pipeline():
    """Execute the complete 5-step legal document review pipeline"""

    logger.info("=" * 60)
    logger.info("LEGAL DOCUMENT REVIEW AGENT - HYBRID RAG + GROK")
    logger.info("=" * 60)

    # STEP 1: Data Preparation
    logger.info("\n[STEP 1] Preparing legal documents...")
    contracts = download_sample_contracts()
    logger.info(f"✓ {len(contracts)} documents ready")

    # STEP 2-4: Initialize RAG Pipeline
    logger.info("\n[STEP 2-4] Initializing Hybrid RAG Pipeline...")
    logger.info("  - STEP 2: Chunking with SentenceSplitter (512 tokens, 20% overlap)")
    logger.info("  - STEP 3: Building Vector Index (ChromaDB + HuggingFace embeddings)")
    logger.info("  - STEP 3: Creating Hybrid Retriever (BM25 + Vector)")
    logger.info("  - STEP 4: Setting up Re-ranker (SentenceTransformer cross-encoder)")

    try:
        rag_pipeline = initialize_rag_pipeline()
        logger.info("✓ RAG Pipeline initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing RAG pipeline: {e}")
        return

    # STEP 5: Initialize Grok Legal Agent
    logger.info("\n[STEP 5] Initializing Grok Legal Review Agent...")
    agent = GrokLegalReviewAgent(
        rag_pipeline=rag_pipeline, grok_api_key=settings.xai_api_key
    )
    logger.info("✓ Agent ready")

    # Sample queries for legal review
    sample_queries = [
        "What are the liability and indemnification clauses?",
        "What are the termination and severance conditions?",
        "What confidentiality obligations exist?",
        "What are the force majeure clauses?",
    ]

    # Run reviews
    reviews = []
    for query in sample_queries:
        logger.info(f"\n{'─' * 60}")
        logger.info(f"Query: {query}")
        logger.info("─" * 60)

        try:
            analysis = agent.generate_legal_analysis(query, {})
            reviews.append(analysis)

            # Display results
            print(f"\n📋 Analysis Summary:")
            print(f"   {analysis['legal_analysis']['summary']}")

            print(f"\n⚠️  Risk Assessment:")
            risks = analysis["legal_analysis"]["risk_assessment"]
            print(f"   Risk Level: {risks['risk_level']}")
            print(f"   Issues: {', '.join(risks['critical_issues']) if risks['critical_issues'] else 'None'}")

            print(f"\n✅ Recommendations:")
            for rec in analysis["legal_analysis"]["recommendations"]:
                print(f"   • {rec}")

        except Exception as e:
            logger.error(f"Error processing query: {e}")

    # ROI Analysis
    logger.info("\n" + "=" * 60)
    logger.info("ROI ANALYSIS - BUILD vs BUY")
    logger.info("=" * 60)

    metrics = ReviewMetricsConfig()
    roi = agent.calculate_roi(metrics.to_dict())

    print(f"\n💰 Cost-Benefit Analysis:")
    print(f"   Manual Review: {roi['manual_review_hours_per_doc']} hours/doc")
    print(f"   Agent Review: {roi['agent_review_hours_per_doc']} hours/doc")
    print(f"   Time Saved: {roi['hours_saved_per_doc']} hours/doc")
    print(f"\n   Annual Volume: {roi['annual_documents_reviewed']} documents")
    print(f"   Total Hours Saved: {roi['total_hours_saved_annually']} hours")
    print(f"   Gross Labor Savings: ${roi['gross_labor_savings']:,.2f}")
    print(f"\n   Annual API Costs: ${roi['annual_api_costs']:,.2f}")
    print(f"   Infrastructure Costs: ${roi['annual_infrastructure_costs']:,.2f}")
    print(f"   Total Annual Costs: ${roi['total_annual_costs']:,.2f}")
    print(f"\n   NET ANNUAL SAVINGS: ${roi['net_savings_annually']:,.2f}")
    print(f"   ROI: {roi['roi_percentage']:.0f}%")
    print(f"   Payback Period: {roi['payback_period_months']:.1f} months")

    # Build vs Buy Comparison
    logger.info("\n" + "─" * 60)
    logger.info("BUILD vs BUY Comparison")
    logger.info("─" * 60)

    print("\n🏗️  BUILD Approach (This Implementation):")
    print(f"   Monthly Cost: ${roi['total_annual_costs']/12:,.2f}")
    print(f"   Setup Time: 2-3 weeks")
    print(f"   Maintenance: Ongoing (model updates, data refresh)")
    print(f"   Control: Full customization over logic")
    print(f"   Scalability: Unlimited (self-hosted)")

    print("\n💳 BUY Approach (3rd Party SaaS):")
    print(f"   Monthly Cost: ~$2,000-3,000")
    print(f"   Setup Time: 1-2 weeks")
    print(f"   Per-Document Cost: ~$25/doc")
    print(f"   Maintenance: Vendor-managed")
    print(f"   Customization: Limited to vendor features")
    print(f"   Services: LawGeex, LegalSifter, Ironclad AI")

    # Generate and save report
    logger.info("\n" + "=" * 60)
    logger.info("GENERATING COMPREHENSIVE REPORT")
    logger.info("=" * 60)

    if reviews:
        report = agent.generate_report(reviews[0], roi)

        output_file = Path("legal_review_report.json")
        with open(output_file, "w") as f:
            json.dump(report, f, indent=2, default=str)

        logger.info(f"\n✓ Report saved to {output_file}")

    logger.info("\n" + "=" * 60)
    logger.info("✅ PIPELINE COMPLETE")
    logger.info("=" * 60)


def run_interactive_review():
    """Interactive mode for document review"""
    logger.info("\nInitializing RAG Pipeline...")
    rag_pipeline = initialize_rag_pipeline()
    agent = GrokLegalReviewAgent(rag_pipeline=rag_pipeline)

    print("\n" + "=" * 60)
    print("LEGAL DOCUMENT REVIEW AGENT - INTERACTIVE MODE")
    print("=" * 60)
    print("\nEnter legal review queries (type 'quit' to exit):")
    print("Example: 'What are the liability clauses?'")
    print("         'Identify termination conditions'")
    print("-" * 60)

    while True:
        query = input("\n📝 Query: ").strip()
        if query.lower() in ["quit", "exit", "q"]:
            break

        try:
            analysis = agent.generate_legal_analysis(query, {})

            print(f"\n✅ Analysis Results:")
            print(f"Risk Level: {analysis['legal_analysis']['risk_assessment']['risk_level']}")
            print(f"\nTop Clauses:")
            for i, clause in enumerate(
                analysis["legal_analysis"]["identified_clauses"][:3], 1
            ):
                print(f"  {i}. {clause['clause']}")
                print(f"     Confidence: {clause['confidence']:.1%}")

            print(f"\nRecommendations:")
            for rec in analysis["legal_analysis"]["recommendations"]:
                print(f"  • {rec}")

        except Exception as e:
            logger.error(f"Error: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        run_interactive_review()
    else:
        run_legal_review_pipeline()
