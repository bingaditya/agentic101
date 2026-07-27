"""
Legal Document Review Agent
Hybrid RAG + Grok LLM for automated legal document analysis
"""

__version__ = "1.0.0"
__author__ = "Legal AI Team"

from .config import settings
from .rag_pipeline import LegalRAGPipeline, initialize_rag_pipeline
from .legal_agent import GrokLegalReviewAgent, ReviewMetricsConfig
from .data_prep import download_sample_contracts, get_contract_files

__all__ = [
    "settings",
    "LegalRAGPipeline",
    "initialize_rag_pipeline",
    "GrokLegalReviewAgent",
    "ReviewMetricsConfig",
    "download_sample_contracts",
    "get_contract_files",
]
