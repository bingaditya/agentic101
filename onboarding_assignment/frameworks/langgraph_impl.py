"""
FRAMEWORK 2: LANGGRAPH
Graph-based workflow with StateGraph
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import TypedDict

from langgraph.graph import StateGraph

# Add shared to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'shared'))

from schemas import CustomerInput
from test_data import TEST_CUSTOMERS
from workflow import step_1_validate, step_2_draft_email, step_3_generate_tasks, step_4_log_results

# Setup
RESULTS_DIR = Path(__file__).parent.parent / "results" / "langgraph"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


class OnboardingState(TypedDict):
    """State flowing through graph"""
    customer: dict
    validation: dict
    email: dict
    tasks: dict
    result: dict


def node_validate(state: OnboardingState) -> OnboardingState:
    """Graph node: Validate"""
    customer = CustomerInput(**state["customer"])
    validation = step_1_validate(customer)
    state["validation"] = validation.model_dump()
    return state


def node_draft_email(state: OnboardingState) -> OnboardingState:
    """Graph node: Draft email"""
    customer = CustomerInput(**state["customer"])
    from schemas import ValidationResult
    validation = ValidationResult(**state["validation"])
    email = step_2_draft_email(customer, validation)
    state["email"] = email.model_dump()
    return state


def node_generate_tasks(state: OnboardingState) -> OnboardingState:
    """Graph node: Generate tasks"""
    customer = CustomerInput(**state["customer"])
    from schemas import ValidationResult
    validation = ValidationResult(**state["validation"])
    tasks = step_3_generate_tasks(customer, validation)
    state["tasks"] = tasks.model_dump()
    return state


def node_log_results(state: OnboardingState) -> OnboardingState:
    """Graph node: Log results"""
    customer = CustomerInput(**state["customer"])
    from schemas import ValidationResult
    validation = ValidationResult(**state["validation"])
    from schemas import WelcomeEmail, TaskList
    email = WelcomeEmail(**state["email"])
    tasks = TaskList(**state["tasks"])
    result = step_4_log_results(customer, validation, email, tasks)
    state["result"] = result.model_dump(mode='json')
    return state


def create_graph():
    """Create workflow graph"""
    graph = StateGraph(OnboardingState)

    graph.add_node("validate", node_validate)
    graph.add_node("email", node_draft_email)
    graph.add_node("tasks", node_generate_tasks)
    graph.add_node("log", node_log_results)

    graph.add_edge("validate", "email")
    graph.add_edge("email", "tasks")
    graph.add_edge("tasks", "log")

    graph.set_entry_point("validate")
    graph.set_finish_point("log")

    return graph.compile()


def process_customer(customer: CustomerInput, workflow) -> dict:
    """Process customer through graph"""

    print(f"\n{'='*70}")
    print(f"Processing: {customer.first_name} {customer.last_name}")
    print(f"{'='*70}")

    try:
        state = {
            "customer": customer.model_dump(),
            "validation": {},
            "email": {},
            "tasks": {},
            "result": {}
        }

        result_state = workflow.invoke(state)
        result = result_state["result"]
        print(f"✅ Complete: {result['overall_status']}")
        return result

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return {"error": str(e)}


def main():
    print("\n" + "="*70)
    print("🏦 LANGGRAPH IMPLEMENTATION")
    print("="*70)

    workflow = create_graph()
    results = []

    for i, customer in enumerate(TEST_CUSTOMERS, 1):
        result = process_customer(customer, workflow)
        results.append(result)

        if "error" not in result:
            result_file = RESULTS_DIR / f"{i:02d}_{customer.email.replace('@', '_')}.json"
            with open(result_file, 'w') as f:
                json.dump(result, f, indent=2, default=str)

    print(f"\n{'='*70}")
    print(f"✅ Processed: {len(TEST_CUSTOMERS)} customers")

    with open(RESULTS_DIR / "summary.json", 'w') as f:
        json.dump({
            "framework": "LangGraph",
            "timestamp": datetime.now().isoformat(),
            "total": len(TEST_CUSTOMERS),
            "results": results
        }, f, indent=2, default=str)


if __name__ == "__main__":
    main()
