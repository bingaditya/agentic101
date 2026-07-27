"""
FRAMEWORK 3: MICROSOFT AGENT FRAMEWORK
Enterprise workflow with action handlers
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime

# Add shared to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'shared'))

from schemas import CustomerInput, ValidationResult, WelcomeEmail, TaskList
from test_data import TEST_CUSTOMERS
from workflow import step_1_validate, step_2_draft_email, step_3_generate_tasks, step_4_log_results

# Setup
RESULTS_DIR = Path(__file__).parent.parent / "results" / "microsoft"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


class OnboardingWorkflow:
    """Enterprise workflow handler"""

    def __init__(self):
        self.customer = None
        self.validation = None
        self.email = None
        self.tasks = None

    def handle_validate(self, customer: CustomerInput) -> ValidationResult:
        """Action handler: Validate"""
        self.customer = customer
        self.validation = step_1_validate(customer)
        return self.validation

    def handle_draft_email(self) -> WelcomeEmail:
        """Action handler: Draft email"""
        self.email = step_2_draft_email(self.customer, self.validation)
        return self.email

    def handle_generate_tasks(self) -> TaskList:
        """Action handler: Generate tasks"""
        self.tasks = step_3_generate_tasks(self.customer, self.validation)
        return self.tasks

    def handle_log_results(self) -> dict:
        """Action handler: Log results"""
        result = step_4_log_results(
            self.customer,
            self.validation,
            self.email,
            self.tasks
        )
        return result.model_dump(mode='json')

    def execute(self, customer: CustomerInput) -> dict:
        """Execute complete workflow"""
        try:
            self.handle_validate(customer)
            self.handle_draft_email()
            self.handle_generate_tasks()
            result = self.handle_log_results()
            return result
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return {"error": str(e)}


def process_customer(customer: CustomerInput) -> dict:
    """Process customer through workflow"""

    print(f"\n{'='*70}")
    print(f"Processing: {customer.first_name} {customer.last_name}")
    print(f"{'='*70}")

    workflow = OnboardingWorkflow()
    result = workflow.execute(customer)

    if "error" not in result:
        print(f"✅ Complete: {result['overall_status']}")

    return result


def main():
    print("\n" + "="*70)
    print("🏦 MICROSOFT AGENT FRAMEWORK IMPLEMENTATION")
    print("="*70)

    results = []

    for i, customer in enumerate(TEST_CUSTOMERS, 1):
        result = process_customer(customer)
        results.append(result)

        if "error" not in result:
            result_file = RESULTS_DIR / f"{i:02d}_{customer.email.replace('@', '_')}.json"
            with open(result_file, 'w') as f:
                json.dump(result, f, indent=2, default=str)

    print(f"\n{'='*70}")
    print(f"✅ Processed: {len(TEST_CUSTOMERS)} customers")

    with open(RESULTS_DIR / "summary.json", 'w') as f:
        json.dump({
            "framework": "Microsoft Agent Framework",
            "timestamp": datetime.now().isoformat(),
            "total": len(TEST_CUSTOMERS),
            "results": results
        }, f, indent=2, default=str)


if __name__ == "__main__":
    main()
