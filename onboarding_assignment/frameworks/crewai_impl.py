"""
FRAMEWORK 4: CREWAI
Multi-agent crew with specialized roles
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
RESULTS_DIR = Path(__file__).parent.parent / "results" / "crewai"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


class ValidatorAgent:
    """Specialist: Customer Validator"""

    def validate(self, customer: CustomerInput):
        print("✅ [VALIDATOR] Checking customer data...")
        return step_1_validate(customer)


class EmailSpecialist:
    """Specialist: Email Composer"""

    def compose(self, customer: CustomerInput, validation):
        print("✉️  [EMAIL_SPECIALIST] Crafting welcome email...")
        return step_2_draft_email(customer, validation)


class TaskCoordinator:
    """Specialist: Task Planner"""

    def plan(self, customer: CustomerInput, validation):
        print("📋 [TASK_COORDINATOR] Planning workflow tasks...")
        return step_3_generate_tasks(customer, validation)


class AuditLogger:
    """Specialist: Audit Logger"""

    def log(self, customer: CustomerInput, validation, email, tasks):
        print("📊 [AUDIT_LOGGER] Recording onboarding trail...")
        return step_4_log_results(customer, validation, email, tasks)


class OnboardingCrew:
    """Crew orchestrating specialist agents"""

    def __init__(self):
        self.validator = ValidatorAgent()
        self.email_specialist = EmailSpecialist()
        self.task_coordinator = TaskCoordinator()
        self.audit_logger = AuditLogger()

    def execute_mission(self, customer: CustomerInput) -> dict:
        """Execute onboarding mission"""

        try:
            # Agent 1: Validate
            validation = self.validator.validate(customer)

            # Agent 2: Compose email
            email = self.email_specialist.compose(customer, validation)

            # Agent 3: Plan tasks
            tasks = self.task_coordinator.plan(customer, validation)

            # Agent 4: Log results
            result = self.audit_logger.log(customer, validation, email, tasks)

            return result.model_dump(mode='json')

        except Exception as e:
            print(f"❌ Mission failed: {str(e)}")
            return {"error": str(e)}


def process_customer(customer: CustomerInput, crew: OnboardingCrew) -> dict:
    """Process customer through crew"""

    print(f"\n{'='*70}")
    print(f"Processing: {customer.first_name} {customer.last_name}")
    print(f"{'='*70}")

    result = crew.execute_mission(customer)

    if "error" not in result:
        print(f"✅ Complete: {result['overall_status']}")

    return result


def main():
    print("\n" + "="*70)
    print("🏦 CREWAI IMPLEMENTATION")
    print("="*70)

    crew = OnboardingCrew()
    results = []

    for i, customer in enumerate(TEST_CUSTOMERS, 1):
        result = process_customer(customer, crew)
        results.append(result)

        if "error" not in result:
            result_file = RESULTS_DIR / f"{i:02d}_{customer.email.replace('@', '_')}.json"
            with open(result_file, 'w') as f:
                json.dump(result, f, indent=2, default=str)

    print(f"\n{'='*70}")
    print(f"✅ Processed: {len(TEST_CUSTOMERS)} customers")

    with open(RESULTS_DIR / "summary.json", 'w') as f:
        json.dump({
            "framework": "CrewAI",
            "timestamp": datetime.now().isoformat(),
            "total": len(TEST_CUSTOMERS),
            "results": results
        }, f, indent=2, default=str)


if __name__ == "__main__":
    main()
