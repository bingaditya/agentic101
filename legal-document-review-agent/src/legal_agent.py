"""
STEP 5: Legal Review Agent with Grok (xAI) LLM + ROI Analysis
Uses Grok for document reasoning and generates ROI calculations
"""
import logging
from typing import Dict, Any, List
from datetime import datetime
import json

from rag_pipeline import LegalRAGPipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GrokLegalReviewAgent:
    """Legal Document Review Agent powered by Grok"""

    def __init__(self, rag_pipeline: LegalRAGPipeline, grok_api_key: str = None):
        self.rag_pipeline = rag_pipeline
        self.grok_api_key = grok_api_key
        self.review_history = []

        # For demo purposes, we'll show the structure without actual API call
        # In production, integrate xAI's Grok API here
        logger.info("Grok Legal Review Agent initialized")

    def generate_legal_analysis(
        self, query: str, document_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate legal analysis using Grok reasoning
        Analyzes clauses, identifies risks, and provides recommendations
        """
        logger.info(f"Generating legal analysis for: {query}")

        # RAG retrieval
        rag_results = self.rag_pipeline.review_document(query)

        # Prepare context for Grok
        context_text = self._prepare_context(rag_results, document_context)

        # In production: call Grok API for reasoning
        # grok_response = self._call_grok_api(context_text, query)

        # Demo response structure (shows what Grok would generate)
        analysis = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "rag_context": rag_results,
            "legal_analysis": {
                "summary": self._generate_summary(rag_results),
                "identified_clauses": self._analyze_clauses(rag_results),
                "risk_assessment": self._assess_risks(rag_results),
                "recommendations": self._generate_recommendations(rag_results),
            },
            "reasoning_trace": "Grok reasoning would appear here",
        }

        self.review_history.append(analysis)
        return analysis

    def _prepare_context(
        self, rag_results: Dict[str, Any], doc_context: Dict[str, Any]
    ) -> str:
        """Prepare context for Grok API call"""
        context = f"""
Document Review Context:
Query: {rag_results['query']}

Retrieved Clauses:
"""
        for result in rag_results["top_k_results"]:
            context += f"\n- {result['text'][:300]}"

        context += f"\n\nKey Terms Found: {', '.join(rag_results['insights']['key_terms_found'])}"
        context += f"\nRisk Areas: {', '.join(rag_results['insights']['risk_areas'])}"

        return context

    def _generate_summary(self, rag_results: Dict[str, Any]) -> str:
        """Generate high-level summary of findings"""
        insights = rag_results["insights"]
        return (
            f"Document review identified {len(insights['relevant_clauses'])} relevant "
            f"clauses with {len(insights['key_terms_found'])} key legal terms."
        )

    def _analyze_clauses(self, rag_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze individual clauses for legal implications"""
        return [
            {
                "clause": clause["text"][:100] + "...",
                "confidence": float(clause["confidence"]),
                "legal_implication": f"Confidence level: {clause['confidence']:.2%}",
            }
            for clause in rag_results["insights"]["relevant_clauses"]
        ]

    def _assess_risks(self, rag_results: Dict[str, Any]) -> Dict[str, Any]:
        """Assess legal and contractual risks"""
        risk_areas = rag_results["insights"]["risk_areas"]
        return {
            "identified_risks": risk_areas,
            "risk_level": "HIGH" if len(risk_areas) > 2 else "MEDIUM" if risk_areas else "LOW",
            "critical_issues": [r for r in risk_areas if any(x in r.lower() for x in ["unlimited", "liability"])],
        }

    def _generate_recommendations(self, rag_results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        risk_areas = rag_results["insights"]["risk_areas"]

        if "Unlimited liability exposure" in risk_areas:
            recommendations.append("Cap liability to amount paid in prior 12 months")

        if "Indemnification obligations" in risk_areas:
            recommendations.append("Review indemnity scope and add carve-outs for willful negligence")

        if "Termination rights" in risk_areas:
            recommendations.append("Clarify notice period and severance obligations")

        if not recommendations:
            recommendations.append("Document appears standard; recommend legal review of unusual terms")

        return recommendations

    def calculate_roi(self, review_metrics: Dict[str, Any]) -> Dict[str, float]:
        """
        STEP 5: Calculate ROI savings
        Compare manual review (2 hrs) vs agent review (20 min)
        """
        logger.info("Calculating ROI...")

        # Baseline metrics
        manual_review_hours = 2.0
        agent_review_hours = 20 / 60  # 20 minutes
        time_saved_per_doc = manual_review_hours - agent_review_hours

        # Business metrics (from review_metrics)
        hourly_rate = review_metrics.get("hourly_rate", 150)  # $/hour for lawyer
        annual_volume = review_metrics.get("annual_document_volume", 100)
        infrastructure_cost = review_metrics.get("infrastructure_cost", 500)  # Monthly
        api_cost_per_doc = review_metrics.get("api_cost_per_doc", 0.50)  # Grok API call

        # Calculations
        time_saved_annually = time_saved_per_doc * annual_volume
        labor_savings_annually = time_saved_annually * hourly_rate
        api_costs_annually = api_cost_per_doc * annual_volume
        infrastructure_costs_annually = infrastructure_cost * 12

        roi_calculation = {
            "manual_review_hours_per_doc": manual_review_hours,
            "agent_review_hours_per_doc": round(agent_review_hours, 3),
            "hours_saved_per_doc": round(time_saved_per_doc, 3),
            "annual_documents_reviewed": annual_volume,
            "total_hours_saved_annually": round(time_saved_annually, 1),
            "hourly_rate": hourly_rate,
            "gross_labor_savings": round(labor_savings_annually, 2),
            "annual_api_costs": round(api_costs_annually, 2),
            "annual_infrastructure_costs": round(infrastructure_costs_annually, 2),
            "total_annual_costs": round(api_costs_annually + infrastructure_costs_annually, 2),
            "net_savings_annually": round(
                labor_savings_annually - api_costs_annually - infrastructure_costs_annually, 2
            ),
            "roi_percentage": round(
                (
                    (labor_savings_annually - api_costs_annually - infrastructure_costs_annually)
                    / (api_costs_annually + infrastructure_costs_annually)
                    * 100
                )
                if (api_costs_annually + infrastructure_costs_annually) > 0
                else 0,
                1,
            ),
            "payback_period_months": round(
                (api_costs_annually + infrastructure_costs_annually) / (labor_savings_annually / 12), 1
            )
            if (labor_savings_annually / 12) > 0
            else 0,
        }

        return roi_calculation

    def generate_report(
        self, analysis: Dict[str, Any], roi_metrics: Dict[str, float]
    ) -> Dict[str, Any]:
        """Generate comprehensive legal review report with ROI"""
        report = {
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "model": "Grok (xAI)",
                "rag_backend": "LlamaIndex + ChromaDB + HuggingFace",
            },
            "analysis": analysis,
            "roi_analysis": roi_metrics,
            "build_vs_buy": {
                "build_approach": {
                    "monthly_cost": roi_metrics.get("total_annual_costs", 0) / 12,
                    "setup_time": "2-3 weeks",
                    "maintenance": "Ongoing - model updates, data refresh",
                    "customization": "Full control over logic and models",
                },
                "buy_approach": {
                    "services": ["LawGeex", "LegalSifter", "Ironclad AI"],
                    "typical_monthly_cost": 2000,
                    "typical_document_cost": 25,
                    "setup_time": "1-2 weeks",
                    "maintenance": "Vendor-managed",
                    "customization": "Limited to vendor options",
                },
            },
        }
        return report


class ReviewMetricsConfig:
    """Configuration for ROI calculation"""

    def __init__(self):
        self.hourly_rate = 150  # Lawyer hourly rate
        self.annual_document_volume = 100  # Documents per year
        self.infrastructure_cost = 500  # Monthly cost (server, DB, etc.)
        self.api_cost_per_doc = 0.50  # Cost per Grok API call

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hourly_rate": self.hourly_rate,
            "annual_document_volume": self.annual_document_volume,
            "infrastructure_cost": self.infrastructure_cost,
            "api_cost_per_doc": self.api_cost_per_doc,
        }


if __name__ == "__main__":
    logger.info("Legal Agent module loaded")
