import json
import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables FIRST
load_dotenv()

# Get API key and set it as environment variable BEFORE importing genai
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

os.environ['GOOGLE_API_KEY'] = GEMINI_API_KEY

# Now import after setting env var
from google.generativeai.generative_models import GenerativeModel
import google.generativeai as genai

from db.database_utils import (
    get_employee_leave_balance,
    check_team_availability,
    check_sprint_conflicts,
    get_leave_policy,
    add_leave_request,
    approve_leave_request
)

MODEL_ID = "gemini-3.6-flash"
model = GenerativeModel(MODEL_ID)

# Load prompts from skills folder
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


def invoke_bedrock(system_prompt: str, user_message: str, max_tokens: int = 1024) -> str:
    """Invoke Google Gemini model"""
    try:
        full_prompt = f"{system_prompt}\n\n{user_message}"
        response = model.generate_content(full_prompt)
        return response.text

    except Exception as e:
        print(f"❌ Gemini Error: {str(e)}")
        return ""


# ============================================
# STEP 1: PARSE LEAVE REQUEST
# ============================================
def parse_leave_request(request_text: str) -> dict:
    """Parse leave request using Chain-of-Thought"""
    print("\n🔍 [STEP 1] PARSING LEAVE REQUEST...")

    prompt_template = load_prompt("parse_request.md")
    parse_prompt = prompt_template.format(request_text=request_text)

    system_prompt = "You are an HR assistant. Extract leave request details and respond ONLY with valid JSON."

    response = invoke_bedrock(system_prompt, parse_prompt)

    try:
        # Remove markdown code blocks if present
        if "```" in response:
            response = response.split("```")[1]
            if response.startswith("json"):
                response = response[4:]

        parsed_data = json.loads(response.strip())
        print(f"   ✅ Employee: {parsed_data.get('employee_id')}")
        print(f"   ✅ Duration: {parsed_data.get('days_requested')} days")
        print(f"   ✅ Dates: {parsed_data.get('start_date')} to {parsed_data.get('end_date')}")

        return parsed_data

    except json.JSONDecodeError:
        print(f"   ❌ Failed to parse request")
        return {"error": "Failed to parse request"}


# ============================================
# STEP 2: CHECK LEAVE BALANCE
# ============================================
def check_leave_balance(parsed_data: dict) -> dict:
    """Check employee leave balance from SQLite"""
    print("\n📊 [STEP 2] CHECKING LEAVE BALANCE...")

    employee_id = parsed_data.get('employee_id')

    if not employee_id:
        print(f"   ❌ Employee ID not found")
        return {"status": "rejected", "reason": "Employee ID is required"}

    leave_balance = get_employee_leave_balance(str(employee_id))

    if "error" in leave_balance:
        print(f"   ❌ {leave_balance['error']}")
        return {"status": "rejected", "reason": leave_balance['error']}

    available = leave_balance.get('available_leaves', 0)
    requested = parsed_data.get('days_requested', 0)

    print(f"   📋 Available: {available} days")
    print(f"   📋 Requested: {requested} days")

    if requested > available:
        print(f"   ❌ Insufficient leave balance")
        return {
            "status": "rejected",
            "reason": f"Only {available} days available, {requested} days requested"
        }

    print(f"   ✅ Balance sufficient")
    return {
        "status": "approved",
        "employee_name": leave_balance.get('name'),
        "department": leave_balance.get('department'),
        "available_leaves": available,
        "requested_leaves": requested
    }


# ============================================
# STEP 3: CHECK TEAM AVAILABILITY
# ============================================
def check_team_availability_step(parsed_data: dict) -> dict:
    """Check team member availability"""
    print("\n👥 [STEP 3] CHECKING TEAM AVAILABILITY...")

    start_date = parsed_data.get('start_date')
    end_date = parsed_data.get('end_date')
    employee_id = parsed_data.get('employee_id')

    if not employee_id or not start_date or not end_date:
        return {"status": "warning", "message": "Cannot check availability - missing required data", "unavailable_count": 0}

    availability = check_team_availability(str(start_date), str(end_date), exclude_employee=str(employee_id))

    unavailable_count = len(availability.get('unavailable_members', {}))

    print(f"   📅 Period: {start_date} to {end_date}")
    print(f"   👥 Team members on leave: {unavailable_count}")

    if unavailable_count > 3:
        print(f"   ⚠️  Multiple team members unavailable")
        return {
            "status": "warning",
            "message": "Multiple team members unavailable during this period",
            "unavailable_count": unavailable_count
        }

    print(f"   ✅ Team availability acceptable")
    return {
        "status": "approved",
        "unavailable_count": unavailable_count
    }


# ============================================
# STEP 4: APPLY POLICIES
# ============================================
def apply_leave_policies(parsed_data: dict, balance_check: dict, availability_check: dict) -> dict:
    """Apply leave policies using Chain-of-Thought reasoning"""
    print("\n⚖️  [STEP 4] APPLYING POLICIES...")

    days_requested = int(parsed_data.get('days_requested', 0)) if parsed_data.get('days_requested') else 0
    policy = get_leave_policy(days_requested)

    print(f"   📋 Policy: {policy.get('policy_name')}")
    print(f"   ✅ Notice required: {policy.get('min_notice_days')} days")
    print(f"   ✅ Requires approval: {policy.get('requires_approval')}")

    # Chain-of-Thought reasoning
    reasoning_prompt = f"""
Employee Leave Request Analysis:

FACTS:
- Days Requested: {days_requested}
- Leave Balance Status: {balance_check.get('status')}
- Team Availability: {availability_check.get('status')}
- Policy: {policy.get('policy_name')}
- Requires Manager Approval: {policy.get('requires_approval')}

REASONING:
1. Is leave balance sufficient? {balance_check.get('status') == 'approved'}
2. Is team availability acceptable? {availability_check.get('status') in ['approved', 'warning']}
3. Does policy allow auto-approval? {not policy.get('requires_approval')}

DECISION RULES:
- If days <= 3 AND balance sufficient AND team ok → AUTO-APPROVE
- If days > 5 AND requires_approval → NEED HUMAN APPROVAL
- Otherwise → EVALUATE

What should be the decision?
"""

    prompt_template = load_prompt("apply_policies.md")
    policy_prompt = prompt_template.format(
        days_requested=days_requested,
        balance_status=balance_check.get('status'),
        policy_name=policy.get('policy_name'),
        requires_approval=policy.get('requires_approval'),
        team_status=availability_check.get('status')
    )

    system_prompt = "You are an HR policy expert. Analyze leave policies and respond with ONLY: APPROVE or HUMAN_REVIEW"

    response = invoke_bedrock(system_prompt, policy_prompt, max_tokens=100)

    decision = "HUMAN_REVIEW" if "HUMAN" in response.upper() else "APPROVE"

    print(f"   🔍 Policy Decision: {decision}")

    return {
        "policy_decision": decision,
        "requires_human_approval": decision == "HUMAN_REVIEW",
        "reasoning": reasoning_prompt
    }


# ============================================
# STEP 5: HUMAN-IN-THE-LOOP (>5 days)
# ============================================
def send_human_approval_request(parsed_data: dict, all_checks: dict) -> dict:
    """Send approval request to HR Manager (simulated with Teams Adaptive Card)"""
    print("\n📧 [STEP 5] SENDING HUMAN APPROVAL REQUEST...")

    approval_card = {
        "type": "AdaptiveCard",
        "body": [
            {
                "type": "TextBlock",
                "text": "Leave Approval Request",
                "weight": "bolder",
                "size": "large"
            },
            {
                "type": "FactSet",
                "facts": [
                    {"name": "Employee", "value": parsed_data.get('employee_id')},
                    {"name": "Days", "value": str(parsed_data.get('days_requested'))},
                    {"name": "Period", "value": f"{parsed_data.get('start_date')} to {parsed_data.get('end_date')}"},
                    {"name": "Reason", "value": parsed_data.get('reason', 'N/A')}
                ]
            }
        ],
        "actions": [
            {"type": "Action.OpenUrl", "title": "Approve", "url": "https://example.com/approve"},
            {"type": "Action.OpenUrl", "title": "Reject", "url": "https://example.com/reject"}
        ]
    }

    print(f"   📮 Adaptive Card sent to HR Manager")
    print(f"   ⏳ Awaiting approval (simulated)...")
    print(f"\n   Card Content:")
    print(json.dumps(approval_card, indent=2))

    return {
        "status": "pending_approval",
        "card": approval_card,
        "message": "Approval request sent to HR Manager via Teams"
    }


# ============================================
# MAIN DECISION ENGINE
# ============================================
def process_leave_request(request_text: str) -> dict:
    """Process leave request through full workflow"""

    print("\n" + "="*70)
    print("🤖 LEAVE APPROVAL AGENT - CHAIN-OF-THOUGHT WORKFLOW")
    print("="*70)

    # STEP 1: Parse
    parsed_data = parse_leave_request(request_text)
    if "error" in parsed_data:
        return {"status": "error", "message": parsed_data['error']}

    # STEP 2: Check Balance
    balance_check = check_leave_balance(parsed_data)
    if balance_check.get('status') == 'rejected':
        return {"status": "rejected", "reason": balance_check.get('reason')}

    # STEP 3: Check Availability
    availability_check = check_team_availability_step(parsed_data)

    # STEP 4: Apply Policies
    policy_check = apply_leave_policies(parsed_data, balance_check, availability_check)

    # STEP 5: Human-in-the-Loop Decision
    days = int(parsed_data.get('days_requested', 0)) if parsed_data.get('days_requested') else 0

    print("\n" + "="*70)
    print("📋 FINAL DECISION")
    print("="*70)

    if days > 5 or policy_check.get('requires_human_approval'):
        print(f"❌ Days requested ({days}) > 5 days threshold")
        print(f"📧 Requesting human approval...")
        approval_request = send_human_approval_request(parsed_data, {
            'balance': balance_check,
            'availability': availability_check,
            'policy': policy_check
        })

        return {
            "status": "pending_approval",
            "threshold": "5+ days",
            "message": approval_request.get('message'),
            "card": approval_request.get('card'),
            "details": {
                "employee": parsed_data.get('employee_id'),
                "days": days,
                "dates": f"{parsed_data.get('start_date')} to {parsed_data.get('end_date')}"
            }
        }

    else:
        print(f"✅ Days requested ({days}) <= 5 days threshold")
        print(f"✅ AUTO-APPROVED")

        # Update database
        emp_id = parsed_data.get('employee_id')
        if emp_id:
            add_leave_request(
                str(emp_id),
                str(parsed_data.get('start_date', '')),
                str(parsed_data.get('end_date', '')),
                str(parsed_data.get('leave_type', 'vacation'))
            )

        return {
            "status": "approved",
            "decision": "auto_approved",
            "threshold": "<=5 days",
            "message": f"Leave approved for {days} days",
            "details": {
                "employee": parsed_data.get('employee_id'),
                "days": days,
                "dates": f"{parsed_data.get('start_date')} to {parsed_data.get('end_date')}"
            }
        }


# ============================================
# TEST CASES
# ============================================
def main():
    """Test the agent with different scenarios"""

    print("\n\n")
    print("🧪 TEST CASE 1: 3-DAY LEAVE (Auto-Approve)")
    print("="*70)

    request_1 = """
    Employee ID: john.doe
    Leave Type: vacation
    Start Date: 2024-08-15
    End Date: 2024-08-17
    Days: 3
    Reason: Personal vacation
    """

    result_1 = process_leave_request(request_1)
    print(f"\n✨ Result: {json.dumps(result_1, indent=2)}")

    print("\n\n")
    print("🧪 TEST CASE 2: 10-DAY LEAVE (Needs Human Approval)")
    print("="*70)

    request_2 = """
    Employee ID: jane.smith
    Leave Type: vacation
    Start Date: 2024-08-20
    End Date: 2024-08-29
    Days: 10
    Reason: Summer vacation
    """

    result_2 = process_leave_request(request_2)
    print(f"\n✨ Result: {json.dumps(result_2, indent=2)}")

    print("\n\n")
    print("🧪 TEST CASE 3: INSUFFICIENT BALANCE (Rejection)")
    print("="*70)

    request_3 = """
    Employee ID: jane.smith
    Leave Type: vacation
    Start Date: 2024-08-01
    End Date: 2024-08-15
    Days: 15
    Reason: Extended vacation
    """

    result_3 = process_leave_request(request_3)
    print(f"\n✨ Result: {json.dumps(result_3, indent=2)}")


if __name__ == "__main__":
    main()
