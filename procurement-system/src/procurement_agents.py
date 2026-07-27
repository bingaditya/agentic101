"""
Procurement Approval System - 3-Agent Architecture
Agent 1: Intake (extracts details)
Agent 2: Policy (checks rules)
Agent 3: Orchestrator (routes & approves)
Powered by Grok LLM
"""
import json
import csv
import logging
from datetime import datetime
from typing import Dict, Any, List, Tuple
from groq import Groq
import os
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv(encoding='utf-8-sig')
if not os.getenv("XAI_API_KEY"):
    load_dotenv("../.env", encoding='utf-8-sig')


class IntakeAgent:
    """Agent 1: Extracts vendor, amount, category from natural language"""

    def __init__(self, grok_client: Groq):
        self.client = grok_client

    def extract_request(self, request_text: str) -> Dict[str, Any]:
        """Extract structured data from purchase request"""
        logger.info(f"Intake: Processing request")

        prompt = f"""Extract the following from this purchase request:
- vendor_name (company/person)
- amount (USD number)
- category (IT, Office Supplies, Equipment, Consulting, Travel, Other)
- description (brief purpose)

Request: "{request_text}"

Return ONLY valid JSON with these 4 fields."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=300,
            )

            response_text = response.choices[0].message.content
                
            # Handle None response
            if not response_text:
                response_text = ""
            
            # Remove markdown formatting
            response_text = response_text.strip()
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:].strip()
            
            # Parse JSON safely
            if response_text:
                data = json.loads(response_text)
            else:
                data = {}
            return {
                "status": "extracted",
                "vendor_name": data.get("vendor_name") or "Unknown",
                "amount": float(data.get("amount") or 0),
                "category": data.get("category") or "Other",
                "description": data.get("description") or request_text[:100]
            }


        except Exception as e:
            logger.error(f"Intake error: {e}")
            return {
                "status": "error",
                "vendor_name": "Unknown",
                "amount": 0,
                "category": "Other",
                "description": request_text[:100]
            }


class PolicyAgent:
    """Agent 2: Checks request against procurement policies"""

    def __init__(self, grok_client: Groq):
        self.client = grok_client
        self.policies = self._load_policies()

    def _load_policies(self) -> Dict:
        """Load procurement policies from JSON"""
        import os
        policy_path = os.path.join(os.path.dirname(__file__), "..", "data", "procurement_policies.json")
        with open(policy_path) as f:
            return json.load(f)

    def check_policy(self, vendor: str, amount: float, category: str) -> Dict[str, Any]:
        """Check if request complies with policies"""
        logger.info(f"Policy: Checking {vendor} ${amount} {category}")

        relevant_policies = [
            p for p in self.policies["policies"]
            if p["category"] == category or p["category"] == "General"
        ]

        policy_text = json.dumps(relevant_policies, indent=2)
        prompt = f"""Given these procurement policies:
{policy_text}

Analyze this purchase request:
- Vendor: {vendor}
- Amount: ${amount:,.2f}
- Category: {category}

Identify:
1. Applicable policies
2. Any violations
3. Required approvals

Be concise."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=400,
            )

            analysis = response.choices[0].message.content

            return {
                "status": "checked",
                "analysis": analysis,
                "violations": self._detect_violations(amount, category),
                "required_approvals": self._get_required_approvals(amount)
            }

        except Exception as e:
            logger.error(f"Policy check error: {e}")
            return {
                "status": "error",
                "analysis": f"Error: {str(e)}",
                "violations": [],
                "required_approvals": self._get_required_approvals(amount)
            }

    def _detect_violations(self, amount: float, category: str) -> List[str]:
        """Detect policy violations"""
        violations = []

        if category == "IT" and amount > 10000:
            violations.append("IT purchases >$10K need 3 quotes")

        if amount > 100000:
            violations.append("Purchases >$100K require executive review")

        return violations

    def _get_required_approvals(self, amount: float) -> List[str]:
        """Determine required approvals"""
        approvals = []

        if amount > 5000:
            approvals.append("CFO")
        elif amount > 500:
            approvals.append("Manager")

        return approvals


class ApprovalOrchestrator:
    """Agent 3: Aggregates signals and makes routing decision"""

    def __init__(self, grok_client: Groq):
        self.client = grok_client
        self.approval_log = []

    def make_decision(self, intake_data: Dict, policy_data: Dict, request_id: str) -> Dict[str, Any]:
        """Make final approval decision"""
        logger.info(f"Orchestrator: Making decision for {request_id}")

        amount = intake_data["amount"]
        vendor = intake_data["vendor_name"]
        category = intake_data["category"]

        # Routing logic
        if amount < 500:
            decision = "AUTO_APPROVED"
            approver = "System"
        elif amount < 5000:
            decision = "PENDING_MANAGER"
            approver = "Manager Review Required"
        else:
            decision = "PENDING_CFO"
            approver = "CFO Review Required"

        # Build approval record
        approval_record = {
            "request_id": request_id,
            "timestamp": datetime.now().isoformat(),
            "vendor": vendor,
            "amount": amount,
            "category": category,
            "decision": decision,
            "approver": approver,
            "violations": policy_data.get("violations", []),
            "required_approvals": policy_data.get("required_approvals", [])
        }

        # Log to CSV
        self._log_decision(approval_record)
        self.approval_log.append(approval_record)

        return {
            "status": "decided",
            "decision": decision,
            "approver": approver,
            "record": approval_record
        }

    def _log_decision(self, record: Dict):
        """Log approval decision to CSV"""
        import os
        log_dir = os.path.join(os.path.dirname(__file__), "..", "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, "approval_log.csv")

        # Create header if file doesn't exist
        if not os.path.exists(log_file):
            with open(log_file, "w", newline="") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=[
                        "request_id", "timestamp", "vendor", "amount",
                        "category", "decision", "approver"
                    ]
                )
                writer.writeheader()

        # Append record
        with open(log_file, "a", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "request_id", "timestamp", "vendor", "amount",
                    "category", "decision", "approver"
                ]
            )
            writer.writerow({
                "request_id": record["request_id"],
                "timestamp": record["timestamp"],
                "vendor": record["vendor"],
                "amount": f"${record['amount']:,.2f}",
                "category": record["category"],
                "decision": record["decision"],
                "approver": record["approver"]
            })

        logger.info(f"Logged decision to {log_file}")


class ProcurementSystem:
    """Main system orchestrating all 3 agents"""

    def __init__(self):
        api_key = os.getenv("XAI_API_KEY")
        if not api_key:
            logger.warning("No API key - using demo mode")
            self.demo_mode = True
        else:
            self.demo_mode = False
            self.client = Groq(api_key=api_key)

        # Initialize agents
        if not self.demo_mode:
            self.intake = IntakeAgent(self.client)
            self.policy = PolicyAgent(self.client)
            self.orchestrator = ApprovalOrchestrator(self.client)

    def process_request(self, request_text: str) -> Dict[str, Any]:
        """Process purchase request through all 3 agents"""
        request_id = f"REQ-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        print(f"\n[REQUEST {request_id}] Processing: {request_text[:50]}...")

        if self.demo_mode:
            return self._demo_process(request_text, request_id)

        # Agent 1: Intake
        intake_result = self.intake.extract_request(request_text)
        print(f"  [Intake] Vendor: {intake_result['vendor_name']}, "
              f"Amount: ${intake_result['amount']:,.2f}, "
              f"Category: {intake_result['category']}")

        # Agent 2: Policy
        policy_result = self.policy.check_policy(
            intake_result["vendor_name"],
            intake_result["amount"],
            intake_result["category"]
        )
        print(f"  [Policy] Violations: {policy_result.get('violations', [])}")

        # Agent 3: Orchestrator
        decision_result = self.orchestrator.make_decision(
            intake_result,
            policy_result,
            request_id
        )

        print(f"  [Decision] {decision_result['decision']} - {decision_result['approver']}")

        return {
            "request_id": request_id,
            "intake": intake_result,
            "policy": policy_result,
            "decision": decision_result
        }

    def _demo_process(self, request_text: str, request_id: str) -> Dict[str, Any]:
        """Demo processing without API"""
        # Simulate extraction
        intake_result = {
            "status": "extracted",
            "vendor_name": "Vendor Inc",
            "amount": 3500,
            "category": "IT",
            "description": request_text[:100]
        }

        # Simulate policy check
        policy_result = {
            "status": "checked",
            "analysis": "Matches IT procurement policy",
            "violations": [],
            "required_approvals": ["Manager"]
        }

        # Make decision
        decision = "PENDING_MANAGER" if intake_result["amount"] > 500 else "AUTO_APPROVED"
        decision_result = {
            "status": "decided",
            "decision": decision,
            "approver": "Manager Review Required"
        }

        print(f"  [Intake] Demo: Vendor: {intake_result['vendor_name']}, "
              f"Amount: ${intake_result['amount']:,.2f}")
        print(f"  [Policy] Violations: {policy_result.get('violations', [])}")
        print(f"  [Decision] {decision_result['decision']}")

        return {
            "request_id": request_id,
            "intake": intake_result,
            "policy": policy_result,
            "decision": decision_result
        }


def main():
    """Demo: Process sample purchase requests"""
    print("=" * 70)
    print("PROCUREMENT APPROVAL SYSTEM - 3-AGENT ARCHITECTURE")
    print("=" * 70)

    system = ProcurementSystem()
    print(f"\nMode: {'Demo' if system.demo_mode else 'Live (Grok API)'}")

    # Sample requests
    requests = [
        "Purchase laptops for new hires from Dell, $3,500",
        "Office supplies order, $150",
        "Consulting services from Acme Corp, $12,000",
        "Travel budget for conference, $1,800",
        "Software licenses renewal, $800"
    ]

    for req in requests:
        result = system.process_request(req)

    # Show approval log
    print("\n" + "=" * 70)
    print("APPROVAL LOG (logs/approval_log.csv)")
    print("=" * 70)

    log_file = "logs/approval_log.csv"
    if os.path.exists(log_file):
        with open(log_file) as f:
            print(f.read())
    else:
        print("(No log file created yet)")


if __name__ == "__main__":
    main()
