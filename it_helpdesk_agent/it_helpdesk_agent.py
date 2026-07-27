import json
from datetime import datetime
import os
from typing import Dict, List
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# Get credentials with fallback
base_url = os.getenv("MAQAI_BASE_URL")
api_key = os.getenv("MAQAI_SDK_Key")

if not base_url or not api_key:
    print("⚠️  Error: Missing MAQAI_BASE_URL or MAQAI_SDK_Key in .env file")
    print(f"Base URL: {base_url}")
    print(f"API Key: {'set' if api_key else 'not set'}")
    raise ValueError("Missing required environment variables in .env file")

# Initialize MAQ AI Client
client = OpenAI(
    base_url=base_url,
    api_key=api_key
)

MODEL = "qwen-3.6-27b"

# Load Knowledge Base from JSON file (relative to script directory)
def load_knowledge_base() -> Dict:
    """Load knowledge base from JSON file"""
    script_dir = Path(__file__).parent
    kb_path = script_dir / "knowlwdge_base.json"
    try:
        with open(kb_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"⚠️  Warning: {kb_path} not found. Using empty knowledge base.")
        return {}

KNOWLEDGE_BASE = load_knowledge_base()

# Load prompts from skills folder (relative to script directory)
def load_prompt(filename: str) -> str:
    """Load prompt from skills folder"""
    script_dir = Path(__file__).parent
    prompt_path = script_dir / "skills" / filename
    try:
        with open(prompt_path, "r") as f:
            return f.read()
    except FileNotFoundError:
        print(f"⚠️  Warning: {prompt_path} not found.")
        return ""

# Metrics storage
AGENT_METRICS = {
    "total_tickets": 0,
    "resolved_without_escalation": 0,
    "escalated_tickets": 0,
    "average_confidence": 0.0,
    "session_logs": []
}


def query_sharepoint_kb(problem_category: str) -> Dict | None:
    """Query mock SharePoint knowledge base"""
    if problem_category in KNOWLEDGE_BASE:
        return KNOWLEDGE_BASE[problem_category]
    return None


def llm_perception_phase(ticket_text: str) -> Dict:
    """PERCEPTION: LLM analyzes ticket to understand the problem"""

    # Load perception prompt from skills folder
    prompt_template = load_prompt("perception.md")
    perception_prompt = prompt_template.format(ticket_text=ticket_text)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an expert IT support analyst. Respond only with valid JSON."},
            {"role": "user", "content": perception_prompt}
        ],
        temperature=0.3
    )

    response_text = response.choices[0].message.content

    try:
        if response_text is None:
            raise ValueError("Empty response from LLM")

        # Remove markdown code blocks if present
        if "```" in response_text:
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]

        # Parse JSON
        perception_data = json.loads(response_text.strip())
        return {
            "timestamp": datetime.now().isoformat(),
            "original_ticket": ticket_text,
            "problem_category": perception_data.get("problem_category", "UNKNOWN"),
            "keywords": perception_data.get("keywords", []),
            "severity": perception_data.get("severity", "medium"),
            "confidence": perception_data.get("confidence", 0.0)
        }
    except json.JSONDecodeError as e:
        return {
            "timestamp": datetime.now().isoformat(),
            "original_ticket": ticket_text,
            "problem_category": "UNKNOWN",
            "keywords": [],
            "severity": "medium",
            "confidence": 0.0
        }


def llm_planning_phase(perception_result: Dict) -> Dict:
    """PLANNING: LLM decides what action to take"""

    # Load planning prompt from skills folder and format with perception data
    prompt_template = load_prompt("planning.md")
    planning_prompt = prompt_template.format(
        problem_category=perception_result['problem_category'],
        keywords=', '.join(perception_result['keywords']),
        severity=perception_result['severity'],
        confidence=perception_result['confidence']
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an IT support planning expert. Respond only with valid JSON."},
            {"role": "user", "content": planning_prompt}
        ],
        temperature=0.3
    )

    response_text = response.choices[0].message.content

    try:
        if response_text is None:
            raise ValueError("Empty response from LLM")

        # Remove markdown code blocks if present
        if "```" in response_text:
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]

        # Parse JSON
        plan_data = json.loads(response_text.strip())
        return {
            "problem_category": perception_result["problem_category"],
            "action_plan": plan_data.get("action_plan", []),
            "knowledge_sources": plan_data.get("knowledge_sources", []),
            "requires_escalation": not plan_data.get("can_handle", True),
            "escalation_reason": plan_data.get("escalation_reason", None)
        }
    except json.JSONDecodeError:
        return {
            "problem_category": perception_result["problem_category"],
            "action_plan": ["Unable to plan"],
            "knowledge_sources": [],
            "requires_escalation": True,
            "escalation_reason": "LLM planning failed"
        }


def llm_action_phase(perception_result: Dict, plan: Dict, kb_data: Dict | None = None) -> Dict:
    """ACTION: LLM generates the response"""
    # Load action prompt from skills folder and format with perception data
    prompt_template = load_prompt("action.md")

    kb_content = ""
    if kb_data:
        kb_content = json.dumps(kb_data, indent=2)

    action_prompt = prompt_template.format(
        Ticket=perception_result['original_ticket'],
        Category=perception_result['problem_category'],
        Severity=perception_result['severity'],
        kb_content=kb_content
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a professional IT support agent. Provide clear, helpful responses."},
            {"role": "user", "content": action_prompt}
        ],
        temperature=0.5
    )

    response_text = response.choices[0].message.content or "Unable to generate response"

    return {
        "status": "success" if kb_data else "partial_success",
        "response_type": "LLM_GENERATED",
        "knowledge_retrieved": kb_data is not None,
        "troubleshooting_steps": kb_data.get("runbook_steps", []) if kb_data else [],
        "final_message": response_text,
        "escalation_needed": plan.get("requires_escalation", False)
    }


def reflection_phase(perception_result: Dict, plan: Dict, action_result: Dict) -> Dict:
    """REFLECTION: Evaluate response quality"""

    reflection = {
        "timestamp": datetime.now().isoformat(),
        "evaluation": {},
        "confidence_scores": {},
        "likely_to_resolve": None,
        "quality_rating": 0.0,
        "improvement_suggestions": [],
        "log_entry": {}
    }

    # Evaluate perception quality
    perception_confidence = perception_result["confidence"]
    if perception_confidence >= 0.9:
        reflection["evaluation"]["perception"] = "EXCELLENT"
    elif perception_confidence >= 0.7:
        reflection["evaluation"]["perception"] = "GOOD"
    elif perception_confidence >= 0.5:
        reflection["evaluation"]["perception"] = "FAIR"
    else:
        reflection["evaluation"]["perception"] = "POOR"

    # Evaluate resolution probability
    if action_result["status"] == "success":
        num_steps = len(action_result["troubleshooting_steps"])
        resolution_probability = 0.85 if num_steps >= 5 else 0.70 if num_steps >= 3 else 0.50
        will_resolve = True
    elif action_result["status"] == "escalated":
        resolution_probability = 0.95
        will_resolve = True
    else:
        resolution_probability = 0.30
        will_resolve = False

    reflection["likely_to_resolve"] = will_resolve
    reflection["confidence_scores"]["resolution_probability"] = resolution_probability

    # Calculate quality rating
    quality_components = {
        "perception_quality": 1.0 if reflection["evaluation"]["perception"] == "EXCELLENT" else 0.7,
        "solution_completeness": len(action_result["troubleshooting_steps"]) / 10.0,
        "escalation_readiness": 1.0 if action_result["escalation_needed"] else 0.8,
        "response_clarity": 0.9 if action_result["final_message"] else 0.5
    }

    reflection["quality_rating"] = (
        quality_components["perception_quality"] * 0.3 +
        quality_components["solution_completeness"] * 0.3 +
        quality_components["escalation_readiness"] * 0.2 +
        quality_components["response_clarity"] * 0.2
    )

    # Improvement suggestions
    if perception_result["confidence"] < 0.7:
        reflection["improvement_suggestions"].append("Low perception confidence - might need clarification")
    if len(action_result["troubleshooting_steps"]) < 3:
        reflection["improvement_suggestions"].append("Consider adding more troubleshooting steps to KB")
    if reflection["quality_rating"] < 0.6:
        reflection["improvement_suggestions"].append("Low quality score - consider retraining")

    if not reflection["improvement_suggestions"]:
        reflection["improvement_suggestions"].append("✅ Response quality is good")

    # Log entry
    reflection["log_entry"] = {
        "ticket": perception_result["original_ticket"],
        "category": perception_result["problem_category"],
        "severity": perception_result["severity"],
        "perception_confidence": perception_result["confidence"],
        "response_type": action_result["response_type"],
        "was_escalated": action_result["escalation_needed"],
        "quality_rating": reflection["quality_rating"],
        "resolution_probability": resolution_probability,
        "timestamp": reflection["timestamp"]
    }

    # Update metrics
    AGENT_METRICS["total_tickets"] += 1
    if action_result["escalation_needed"]:
        AGENT_METRICS["escalated_tickets"] += 1
    else:
        AGENT_METRICS["resolved_without_escalation"] += 1
    AGENT_METRICS["session_logs"].append(reflection["log_entry"])

    return reflection


def main():
    """Run full PPAR loop with MAQ AI LLM"""

    print("\n" + "🤖 "*20)
    print("IT HELPDESK FIRST-RESPONDER AGENT - MAQ AI POWERED")
    print("📋 FULL PPAR LOOP WITH LLM")
    print("🤖 "*20)

    sample_tickets = [
        "My VPN is not connecting",
        "I forgot my password",
        "Email is down on my computer"
    ]

    for ticket in sample_tickets:
        print(f"\n\n{'█'*70}")
        print(f"📨 TICKET: {ticket}")
        print(f"{'█'*70}\n")

        # PHASE 1: Perception
        print("🔍 [PHASE 1] Perceiving ticket with LLM...")
        perception_result = llm_perception_phase(ticket)
        print(f"   Category: {perception_result['problem_category']}")
        print(f"   Severity: {perception_result['severity']}")
        print(f"   Confidence: {perception_result['confidence']*100:.0f}%")

        # PHASE 2: Planning
        print("\n📋 [PHASE 2] Planning response with LLM...")
        plan = llm_planning_phase(perception_result)
        print(f"   Action Steps: {len(plan['action_plan'])}")
        print(f"   Escalation Needed: {plan['requires_escalation']}")

        # PHASE 3: Action
        print("\n🔧 [PHASE 3] Generating response...")
        kb_data = query_sharepoint_kb(perception_result["problem_category"])
        action_result = llm_action_phase(perception_result, plan, kb_data)

        # Display response
        print(f"\n{'─'*70}")
        print("AGENT RESPONSE:")
        print(f"{'─'*70}")
        print(action_result["final_message"])
        print(f"{'─'*70}\n")

        # PHASE 4: Reflection
        print("🔄 [PHASE 4] Reflecting on response quality...")
        reflection_result = reflection_phase(perception_result, plan, action_result)
        print(f"   Quality Rating: {reflection_result['quality_rating']*100:.1f}%")
        print(f"   Resolution Probability: {reflection_result['confidence_scores']['resolution_probability']*100:.0f}%")

    # Print metrics
    print("\n" + "="*70)
    print("📈 SESSION METRICS")
    print("="*70)
    print(f"Total Tickets Processed: {AGENT_METRICS['total_tickets']}")
    print(f"Resolved without Escalation: {AGENT_METRICS['resolved_without_escalation']}")
    print(f"Escalated to Level 2: {AGENT_METRICS['escalated_tickets']}")
    if AGENT_METRICS['total_tickets'] > 0:
        resolution_rate = (AGENT_METRICS['resolved_without_escalation'] / AGENT_METRICS['total_tickets'] * 100)
        print(f"Resolution Rate: {resolution_rate:.1f}%")
    print("="*70)


if __name__ == "__main__":
    main()
