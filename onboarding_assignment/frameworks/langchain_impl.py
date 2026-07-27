"""
FRAMEWORK 1: LANGCHAIN
Simple tool-using agent with manual orchestration
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime

# Add shared to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'shared'))

from schemas import CustomerInput
from test_data import TEST_CUSTOMERS
from workflow import step_1_validate, step_2_draft_email, step_3_generate_tasks, step_4_log_results

# Setup
RESULTS_DIR = Path(__file__).parent.parent / "results" / "langchain"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def process_customer(customer: CustomerInput) -> dict:
    """Process customer through all 4 steps"""

    print(f"\n{'='*70}")
    print(f"Processing: {customer.first_name} {customer.last_name}")
    print(f"{'='*70}")

    try:
        # Step 1: Validate
        validation = step_1_validate(customer)

        # Step 2: Draft Email
        email = step_2_draft_email(customer, validation)

        # Step 3: Generate Tasks
        tasks = step_3_generate_tasks(customer, validation)

        # Step 4: Log Results
        result = step_4_log_results(customer, validation, email, tasks)

        print(f"✅ Complete: {result.overall_status}")
        return result.model_dump(mode='json')

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return {"error": str(e)}


def main():
    print("\n" + "="*70)
    print("🏦 LANGCHAIN IMPLEMENTATION")
    print("="*70)

    results = []
    for i, customer in enumerate(TEST_CUSTOMERS, 1):
        result = process_customer(customer)
        results.append(result)

        # Save individual result
        if "error" not in result:
            result_file = RESULTS_DIR / f"{i:02d}_{customer.email.replace('@', '_')}.json"
            with open(result_file, 'w') as f:
                json.dump(result, f, indent=2, default=str)

    # Save summary
    print(f"\n{'='*70}")
    print(f"✅ Processed: {len(TEST_CUSTOMERS)} customers")
    print(f"Results: {RESULTS_DIR}")

    with open(RESULTS_DIR / "summary.json", 'w') as f:
        json.dump({
            "framework": "LangChain",
            "timestamp": datetime.now().isoformat(),
            "total": len(TEST_CUSTOMERS),
            "results": results
        }, f, indent=2, default=str)


if __name__ == "__main__":
    main()
