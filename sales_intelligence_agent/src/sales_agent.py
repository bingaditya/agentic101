"""
Sales Intelligence Agent: orchestrates ChromaDB + memory + Groq AI.
"""

import os
import json
from typing import Dict, Optional
from dotenv import load_dotenv

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    print("⚠️  Groq SDK not installed. Run: pip install groq")

load_dotenv()


class SalesIntelligenceAgent:
    """Main agent orchestrating memory, grounding, and LLM."""

    def __init__(self, chat_history, episodic_memory, grounding_service):
        """Initialize agent with memory and grounding."""
        self.chat_history = chat_history
        self.memory = episodic_memory
        self.grounding = grounding_service

        # Groq LLM setup
        self.groq_api_key = os.getenv('LLM_API_KEY')
        self.llm_model = os.getenv('LLM_MODEL', 'mixtral-8x7b-32768')

        if not self.groq_api_key or not GROQ_AVAILABLE:
            print("⚠️  Groq SDK or API key not configured - using fallback responses")
            self.groq_client = None
        else:
            self.groq_client = Groq(api_key=self.groq_api_key)
            print(f"✅ Groq API configured with model: {self.llm_model}")

    def process_query(self, query: str, salesperson_id: str,
                     use_grounding: bool = True) -> Dict:
        """
        Process query with optional grounding and LLM response.

        Args:
            query: User question about deals
            salesperson_id: Filter results to this salesperson
            use_grounding: Use RAG grounding (True) or direct LLM (False)

        Returns:
            Dict with response, grounding, and metadata
        """
        # Add to chat history
        self.chat_history.add_message("USER", query)

        # Get grounding context if enabled
        grounding_result = None
        context_prompt = ""
        if use_grounding:
            grounding_result = self.grounding.ground_response(
                query=query,
                salesperson_id=salesperson_id
            )
            context_prompt = self.grounding.format_context(grounding_result)

        # Build LLM prompt
        system_prompt = """You are a Sales Intelligence Agent for B2B sales teams.
Your role is to help salespeople by:
1. Retrieving relevant deal information from CRM
2. Identifying blockers and next steps
3. Providing actionable insights
4. Only stating facts found in retrieved documents
5. Never fabricating deal details

Be concise and focus on actionable intelligence."""

        user_prompt = f"""Query: {query}

{context_prompt}

Provide a concise response based on the context above.
If no relevant context available, say so explicitly."""

        # Get LLM response
        response_text = self._call_grok_llm(system_prompt, user_prompt)

        # Verify grounding
        verification = None
        if use_grounding and grounding_result:
            verification = self.grounding.verify_grounding(
                query=query,
                response=response_text,
                retrieved_docs=grounding_result['retrieved_documents']
            )

        # Add to chat history
        self.chat_history.add_message("AGENT", response_text)

        return {
            "query": query,
            "response": response_text,
            "salesperson_id": salesperson_id,
            "grounded": use_grounding,
            "grounding_result": grounding_result,
            "verification": verification,
            "chat_history_length": len(self.chat_history.get_history())
        }

    def _call_grok_llm(self, system_prompt: str, user_prompt: str) -> str:
        """Call Groq API for LLM response."""
        if not self.groq_client:
            return self._fallback_response(user_prompt)

        try:
            response = self.groq_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content

        except Exception as e:
            print(f"⚠️  Groq API error: {e}, using fallback")
            return self._fallback_response(user_prompt)

    def _fallback_response(self, user_prompt: str) -> str:
        """Fallback response when API unavailable."""
        if "blocker" in user_prompt.lower():
            return "I need Grok API to be configured. Please set GROK_API_KEY in .env file."
        elif "next step" in user_prompt.lower():
            return "Unable to provide next steps without LLM access."
        else:
            return "API not configured. Please add your Grok API key to .env"

    def compare_grounded_vs_ungrounded(self, query: str,
                                       salesperson_id: str) -> Dict:
        """
        Side-by-side comparison of grounded vs ungrounded responses.
        """
        # Grounded response
        grounded = self.process_query(
            query=query,
            salesperson_id=salesperson_id,
            use_grounding=True
        )

        # Clear chat history to avoid contamination
        self.chat_history.clear()

        # Ungrounded response
        ungrounded = self.process_query(
            query=query,
            salesperson_id=salesperson_id,
            use_grounding=False
        )

        return {
            "query": query,
            "grounded_response": grounded,
            "ungrounded_response": ungrounded,
            "comparison_notes": "Grounded response retrieves CRM context; ungrounded relies only on LLM knowledge"
        }
