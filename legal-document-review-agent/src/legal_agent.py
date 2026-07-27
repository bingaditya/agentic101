"""
STEP 5: Legal Review Agent with Grok LLM + ROI Analysis
Uses Groq SDK for document reasoning and generates ROI calculations
"""
import logging
from typing import Dict, Any, List
from datetime import datetime
import json

from rag_pipeline import LegalRAGPipeline
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logger.warning("Groq SDK not installed. Install with: pip install groq")

# Groq Models for legal analysis (from xAI Grok models)
GROQ_MODELS = {
    "compound": "grok-compound",  # Best for legal reasoning (70K TPM)
    "compound-mini": "grok-compound-mini",  # Faster, still quality (70K TPM)
    "llama-70b": "llama-3.3-70b-versatile",  # Balanced quality/speed (12K TPM)
    "llama-8b": "llama-3.1-8b-instant",  # Fast, budget option (6K TPM)
}


class GrokLegalReviewAgent:
    """Legal Document Review Agent powered by Groq"""

    def __init__(
        self,
        rag_pipeline: LegalRAGPipeline,
        grok_api_key: str = None,
        model: str = "mixtral",
    ):
        self.rag_pipeline = rag_pipeline
        self.grok_api_key = grok_api_key or settings.xai_api_key
        self.model_name = GROQ_MODELS.get(model, GROQ_MODELS["mixtral"])
        self.review_history = []

        if not GROQ_AVAILABLE:
            logger.warning("Groq SDK not available. Install with: pip install groq")
            self.demo_mode = True
        elif not self.grok_api_key:
            logger.warning("No Groq API key provided. Using demo mode.")
            self.demo_mode = True
        else:
            self.demo_mode = False
            self.client = Groq(api_key=self.grok_api_key)
            logger.info(f"Groq Legal Review Agent initialized with model: {self.model_name}")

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

        # Call Groq API for reasoning
        if self.demo_mode:
            grok_response = self._generate_demo_analysis(rag_results, query)
        else:
            grok_response = self._call_grok_api(context_text, query)

        # Build analysis with Groq insights
        analysis = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "model_used": self.model_name,
            "rag_context": rag_results,
            "legal_analysis": {
                "summary": grok_response.get("summary", self._generate_summary(rag_results)),
                "identified_clauses": self._analyze_clauses(rag_results),
                "risk_assessment": grok_response.get(
                    "risk_assessment", self._assess_risks(rag_results)
                ),
                "recommendations": grok_response.get(
                    "recommendations", self._generate_recommendations(rag_results)
                ),
                "grok_analysis": grok_response.get("grok_analysis", ""),
            },
            "reasoning_trace": grok_response.get("reasoning", ""),
        }

        self.review_history.append(analysis)
        return analysis

    def _call_grok_api(self, context_text: str, query: str) -> Dict[str, Any]:
        """Call Groq API for legal analysis using Groq SDK"""
        logger.info(f"Calling Groq API with model: {self.model_name}")

        prompt = f"""You are an expert legal document reviewer. Analyze the following legal clauses and provide:
1. A clear summary of the key findings
2. Identified risks (HIGH/MEDIUM/LOW)
3. Specific actionable recommendations
4. Any critical issues that require immediate attention

Context:
{context_text}

User Query: {query}

Provide your analysis in JSON format with keys: summary, risk_level, critical_issues, recommendations, analysis"""

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert legal document reviewer."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=2000,
            )

            content = response.choices[0].message.content

            # Parse JSON from response
            try:
                analysis = json.loads(content)
            except json.JSONDecodeError:
                # Fallback if response isn't valid JSON
                analysis = {
                    "summary": content[:200],
                    "risk_level": "MEDIUM",
                    "critical_issues": [],
                    "recommendations": [],
                    "grok_analysis": content,
                }

            logger.info("Groq API call successful")
            return {
                "summary": analysis.get("summary", ""),
                "risk_assessment": {
                    "identified_risks": analysis.get("critical_issues", []),
                    "risk_level": analysis.get("risk_level", "MEDIUM"),
                    "critical_issues": analysis.get("critical_issues", []),
                },
                "recommendations": analysis.get("recommendations", []),
                "grok_analysis": analysis.get("analysis", content),
                "reasoning": content,
            }

        except Exception as e:
            logger.error(f"Groq API error: {e}")
            # Fallback to demo mode
            return self._generate_demo_analysis({}, query)

    def _generate_demo_analysis(
        self, rag_results: Dict[str, Any], query: str
    ) -> Dict[str, Any]:
        """Generate demo analysis when API key not available"""
        logger.info("Using demo mode for analysis")

        return {
            "summary": f"[DEMO MODE] Document review for query: {query}. "
            "Analyzed retrieved clauses for legal implications.",
            "risk_assessment": {
                "identified_risks": [
                    "Unlimited liability exposure",
                    "Indemnification obligations",
                ],
                "risk_level": "MEDIUM",
                "critical_issues": ["Consider liability caps"],
            },
            "recommendations": [
                "Cap liability to amount paid in prior 12 months",
                "Add carve-outs for willful negligence",
                "Clarify termination procedures",
            ],
            "grok_analysis": "[DEMO MODE] This is a placeholder. Connect Grok API key to see real analysis.",
            "reasoning": "Demo mode enabled - add XAI_API_KEY to .env for full Grok integration",
        }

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
