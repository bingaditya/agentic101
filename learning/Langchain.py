"""
LangChain Customer Onboarding Agent
"""

from typing import Optional
import json
import os
import re
from datetime import datetime
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# ==========================================
# TOOL 1: VALIDATE CUSTOMER
# ==========================================

def validate_customer(
    first_name: str,
    last_name: str,
    email: str,
    phone: str,
    deposit: float,
    date_of_birth: Optional[str] = None,
    employment_status: Optional[str] = None
) -> dict:
    """Validate customer data and calculate risk score"""
    
    print(f"\n✅ [TOOL 1] Validating {first_name} {last_name}...")
    
    errors = []
    if not first_name:
        errors.append("First name required")
    if not last_name:
        errors.append("Last name required")
    if not email:
        errors.append("Email required")
    
    warnings = []
    if not date_of_birth:
        warnings.append("Missing date of birth")
    if not employment_status:
        warnings.append("Missing employment status")
    
    risk_score = 0.0
    if not date_of_birth or not employment_status:
        risk_score += 0.30
    
    if deposit > 100000:
        risk_score += 0.20
        warnings.append(f"Large deposit: ${deposit:,.2f}")
    
    if risk_score >= 0.6:
        risk_level = "high"
    elif risk_score >= 0.3:
        risk_level = "medium"
    else:
        risk_level = "low"
    
    print(f"   Risk Level: {risk_level} (Score: {risk_score})")
    
    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "risk_score": round(risk_score, 2),
        "risk_level": risk_level
    }


# ==========================================
# TOOL 2: DRAFT WELCOME EMAIL
# ==========================================

def draft_welcome_email(
    first_name: str,
    account_type: str,
    deposit: float,
    risk_level: str
) -> dict:
    """Draft a professional welcome email"""
    
    print(f"\n✉️  [TOOL 2] Drafting email for {first_name}...")
    
    email_body = f"""Dear {first_name},

Welcome to Our Bank! We're excited to have you as a new {account_type} account holder.

ACCOUNT SUMMARY:
• Account Type: {account_type.capitalize()}
• Initial Deposit: ${deposit:,.2f}
• Status: Active

NEXT STEPS:
1. Complete Know Your Customer (KYC) verification - Due within 1 day
2. Confirm your email address
3. Upload required identification and proof of address
4. Schedule onboarding call with our relationship manager

RESOURCES:
• Help Center: support.ourbank.com/help
• 24/7 Support: 1-800-BANKING

Best regards,
Customer Onboarding Team
Our Bank"""

    prohibited = ["free", "exclusive", "guaranteed", "limited time"]
    has_bad_offers = any(p in email_body.lower() for p in prohibited)
    
    has_pii = bool(re.search(r'\d{3}-\d{2}-\d{4}', email_body))
    
    return {
        "subject": f"Welcome to Our Bank, {first_name}!",
        "body": email_body,
        "tone": "professional",
        "personalization_level": "detailed",
        "has_fabricated_offers": has_bad_offers,
        "has_pii": has_pii
    }


# ==========================================
# TOOL 3: GENERATE TASK LIST
# ==========================================

def generate_task_list(
    first_name: str,
    last_name: str,
    email: str,
    account_type: str,
    risk_level: str
) -> dict:
    """Generate internal task list based on risk"""
    
    print(f"\n📋 [TOOL 3] Generating tasks for {first_name}...")
    
    customer_id = email
    tasks = []
    
    base_tasks = [
        {
            "task_id": "TASK-001",
            "title": "KYC Verification",
            "description": "Complete Know Your Customer verification",
            "priority": "high",
            "due_days": 1,
            "assigned_to": "Compliance Team",
            "category": "kyc"
        },
        {
            "task_id": "TASK-002",
            "title": "Email Confirmation",
            "description": "Confirm email address",
            "priority": "high",
            "due_days": 0,
            "assigned_to": "System",
            "category": "communication"
        },
        {
            "task_id": "TASK-003",
            "title": "Document Upload",
            "description": "Upload identification and proof of address",
            "priority": "high",
            "due_days": 2,
            "assigned_to": "Document Review",
            "category": "document"
        },
        {
            "task_id": "TASK-004",
            "title": "Onboarding Call",
            "description": "Schedule onboarding call with relationship manager",
            "priority": "medium",
            "due_days": 3,
            "assigned_to": "Onboarding Team",
            "category": "communication"
        }
    ]
    
    tasks = base_tasks.copy()
    
    if risk_level == "high":
        tasks.append({
            "task_id": "TASK-005",
            "title": "Fraud Review",
            "description": "Additional fraud investigation required",
            "priority": "high",
            "due_days": 1,
            "assigned_to": "Fraud Team",
            "category": "kyc"
        })
    
    if account_type == "business":
        tasks.append({
            "task_id": f"TASK-{len(tasks)+1:03d}",
            "title": "Business Verification",
            "description": "Verify business registration and ownership",
            "priority": "high",
            "due_days": 2,
            "assigned_to": "Compliance Team",
            "category": "kyc"
        })
    
    return {
        "customer_id": customer_id,
        "total_tasks": len(tasks),
        "high_priority_count": sum(1 for t in tasks if t["priority"] == "high"),
        "tasks": tasks,
        "estimated_completion_days": max(t["due_days"] for t in tasks) if tasks else 0
    }


# ==========================================
# TOOL 4: LOG ONBOARDING RESULT
# ==========================================

def log_onboarding_result(
    first_name: str,
    last_name: str,
    email: str,
    validation_result: dict,
    welcome_email: dict,
    task_list: dict
) -> dict:
    """Log complete onboarding results"""
    
    print(f"\n📊 [TOOL 4] Logging results for {first_name}...")
    
    if not validation_result.get("is_valid"):
        overall_status = "failed"
    elif validation_result.get("warnings"):
        overall_status = "success_with_warnings"
    else:
        overall_status = "success"
    
    return {
        "timestamp": datetime.now().isoformat(),
        "customer_id": email,
        "customer_name": f"{first_name} {last_name}",
        "validation_result": validation_result,
        "welcome_email": welcome_email,
        "task_list": task_list,
        "overall_status": overall_status,
        "notes": f"Processed via LangChain. Risk level: {validation_result.get('risk_level')}"
    }


# ==========================================
# SETUP: Load Environment & LLM
# ==========================================

load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

print("✅ Gemini API loaded")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.7,
    api_key=GEMINI_API_KEY
)

print("✅ LLM initialized")


# ==========================================
# PROCESS CUSTOMER FUNCTION (Direct Orchestration)
# ==========================================

def process_customer(customer_data: dict) -> dict:
    """Process a customer through the onboarding workflow"""
    
    print("\n" + "="*70)
    print(f"Processing: {customer_data['first_name']} {customer_data['last_name']}")
    print("="*70)
    
    try:
        # STEP 1: Validate Customer
        print("\n[STEP 1/4] Validating customer...")
        validation = validate_customer(
            first_name=customer_data.get('first_name'),
            last_name=customer_data.get('last_name'),
            email=customer_data.get('email'),
            phone=customer_data.get('phone'),
            deposit=customer_data.get('deposit'),
            date_of_birth=customer_data.get('date_of_birth'),
            employment_status=customer_data.get('employment_status')
        )
        
        # STEP 2: Draft Welcome Email
        print("\n[STEP 2/4] Drafting welcome email...")
        email = draft_welcome_email(
            first_name=customer_data.get('first_name'),
            account_type=customer_data.get('account_type'),
            deposit=customer_data.get('deposit'),
            risk_level=validation['risk_level']
        )
        
        # STEP 3: Generate Task List
        print("\n[STEP 3/4] Generating task list...")
        tasks = generate_task_list(
            first_name=customer_data.get('first_name'),
            last_name=customer_data.get('last_name'),
            email=customer_data.get('email'),
            account_type=customer_data.get('account_type'),
            risk_level=validation['risk_level']
        )
        
        # STEP 4: Log Results
        print("\n[STEP 4/4] Logging results...")
        log = log_onboarding_result(
            first_name=customer_data.get('first_name'),
            last_name=customer_data.get('last_name'),
            email=customer_data.get('email'),
            validation_result=validation,
            welcome_email=email,
            task_list=tasks
        )
        
        print(f"\n✅ Processing complete! Status: {log['overall_status']}")
        return log
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


# ==========================================
# TEST DATA
# ==========================================

TEST_CUSTOMERS = [
    {
        "first_name": "John",
        "last_name": "Smith",
        "email": "john.smith@email.com",
        "phone": "555-123-4567",
        "account_type": "checking",
        "deposit": 5000,
        "date_of_birth": "1985-05-15",
        "employment_status": "employed"
    },
    {
        "first_name": "Sarah",
        "last_name": "Johnson",
        "email": "sarah.johnson@businesscorp.com",
        "phone": "555-987-6543",
        "account_type": "business",
        "deposit": 50000,
        "date_of_birth": None,
        "employment_status": "business_owner"
    },
    {
        "first_name": "Michael",
        "last_name": "Chen",
        "email": "m.chen@email.com",
        "phone": "555-456-7890",
        "account_type": "savings",
        "deposit": 1000,
        "date_of_birth": None,
        "employment_status": None
    }
]


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():
    """Run the onboarding workflow on test customers"""
    
    print("\n" + "="*70)
    print("🏦 CUSTOMER ONBOARDING WORKFLOW - LANGCHAIN")
    print("="*70)
    
    results = []
    for i, customer in enumerate(TEST_CUSTOMERS, 1):
        print(f"\n{'='*70}")
        print(f"CUSTOMER {i}/{len(TEST_CUSTOMERS)}")
        print(f"{'='*70}")
        
        result = process_customer(customer)
        results.append(result)
    
    # Summary
    print("\n" + "="*70)
    print("📊 FINAL SUMMARY")
    print("="*70)
    successful = sum(1 for r in results if r.get('overall_status') == 'success')
    warnings = sum(1 for r in results if r.get('overall_status') == 'success_with_warnings')
    failed = sum(1 for r in results if r.get('error') or r.get('overall_status') == 'failed')
    
    print(f"✅ Successful: {successful}")
    print(f"⚠️  With Warnings: {warnings}")
    print(f"❌ Failed: {failed}")
    print(f"Total Processed: {len(TEST_CUSTOMERS)}")
    
    # Save results
    output_file = "onboarding_results.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\n💾 Results saved to: {output_file}")


# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":
    main()
