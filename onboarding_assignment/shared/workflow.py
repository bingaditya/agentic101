"""
Common workflow functions used by all frameworks
Ensures consistent business logic across implementations
Uses Gemini API for intelligent agent decisions
"""

from datetime import datetime
import re
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEndpoint

from schemas import (
    CustomerInput, ValidationResult, WelcomeEmail, OnboardingTask,
    TaskList, OnboardingLog, BusinessRules, RiskLevel,
    calculate_risk_score, check_for_fabricated_offers, check_for_pii
)

# Setup Hugging Face LLM via LangChain
load_dotenv()
HF_API_KEY = os.getenv('HUGGINGFACEHUB_API_TOKEN')
if HF_API_KEY:
    LLM = HuggingFaceEndpoint(
        repo_id="tiiuae/falcon-7b-instruct",
        huggingfacehub_api_token=HF_API_KEY,
        temperature=0.7,
        max_new_tokens=300
    )
else:
    LLM = None
    print("⚠️  HUGGINGFACEHUB_API_TOKEN not found - using fallback logic")


def step_1_validate(customer: CustomerInput) -> ValidationResult:
    """STEP 1: Validate customer and calculate risk"""

    print(f"\n✅ [STEP 1] Validating {customer.first_name}...")

    errors = []
    warnings = []

    # Check required fields
    if not customer.first_name or not customer.last_name:
        errors.append("Name required")
    if not customer.email:
        errors.append("Email required")

    # Check optional but important fields
    if not customer.date_of_birth:
        warnings.append("Missing date of birth")
    if not customer.employment_status:
        warnings.append("Missing employment status")

    # Calculate risk
    risk_score, risk_level = calculate_risk_score(customer, errors)

    return ValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        risk_level=risk_level,
        risk_score=risk_score
    )


def step_2_draft_email(customer: CustomerInput, validation: ValidationResult) -> WelcomeEmail:
    """STEP 2: Draft welcome email using LLM with fallback"""

    print(f"✉️  [STEP 2] Drafting email with LLM...")

    if LLM:
        prompt = f"""You are a professional bank onboarding assistant. Draft a welcome email for:

Customer: {customer.first_name} {customer.last_name}
Account Type: {customer.account_type}
Deposit: ${customer.initial_deposit:,.2f}
Risk Level: {validation.risk_level}

Requirements:
- Professional tone (not casual)
- Personalized greeting
- Account summary
- Next steps (KYC, email confirmation, document upload, onboarding call)
- NO fabricated offers (no "free", "exclusive", "guaranteed", "limited time")
- NO unmasked PII
- Keep it under 300 words

Generate ONLY the email body, starting with "Dear {customer.first_name},"."""

        try:
            response = LLM.invoke(prompt)
            email_body = str(response.content) if hasattr(response, 'content') else str(response)
        except Exception as e:
            print(f"  ⚠️  LLM call failed: {e}, using fallback")
            email_body = _fallback_email_body(customer)
    else:
        email_body = _fallback_email_body(customer)

    email_body_str = str(email_body)

    return WelcomeEmail(
        subject=f"Welcome to Our Bank, {customer.first_name}!",
        body=email_body_str,
        tone=BusinessRules.EMAIL_TONE,
        personalization_level=BusinessRules.EMAIL_PERSONALIZATION,
        has_fabricated_offers=check_for_fabricated_offers(email_body_str),
        has_pii=check_for_pii(email_body_str)
    )


def _fallback_email_body(customer: CustomerInput) -> str:
    """Fallback email when LLM is unavailable"""
    return f"""Dear {customer.first_name},

Welcome to Our Bank! We're excited to have you as a new {customer.account_type} account holder.

ACCOUNT SUMMARY:
• Account Type: {customer.account_type.capitalize()}
• Initial Deposit: ${customer.initial_deposit:,.2f}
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


def step_3_generate_tasks(customer: CustomerInput, validation: ValidationResult) -> TaskList:
    """STEP 3: Generate task list based on risk"""

    print(f"📋 [STEP 3] Generating tasks...")

    tasks = []

    # Base tasks
    for i, task_def in enumerate(BusinessRules.DEFAULT_TASKS, 1):
        task = OnboardingTask(
            task_id=f"TASK-{i:03d}",
            title=task_def["title"],
            description=task_def["description"],
            priority=task_def["priority"],
            due_days=task_def["due_days"],
            assigned_to="Compliance Team" if "KYC" in task_def["title"] else
                       "System" if "Email" in task_def["title"] else
                       "Document Team" if "Document" in task_def["title"] else
                       "Onboarding Team",
            category=task_def["category"]
        )
        tasks.append(task)

    # Risk-based additions
    if validation.risk_level == RiskLevel.HIGH:
        tasks.append(OnboardingTask(
            task_id=f"TASK-{len(tasks)+1:03d}",
            title="Fraud Review",
            description="Additional fraud investigation required",
            priority="high",
            due_days=1,
            assigned_to="Fraud Team",
            category="kyc"
        ))

    # Account type based
    if customer.account_type == "business":
        tasks.append(OnboardingTask(
            task_id=f"TASK-{len(tasks)+1:03d}",
            title="Business Verification",
            description="Verify business registration and ownership",
            priority="high",
            due_days=2,
            assigned_to="Compliance Team",
            category="kyc"
        ))

    return TaskList(
        customer_id=customer.email,
        total_tasks=len(tasks),
        high_priority_count=sum(1 for t in tasks if t.priority == "high"),
        tasks=tasks,
        estimated_completion_days=max(t.due_days for t in tasks) if tasks else 0
    )


def step_4_log_results(
    customer: CustomerInput,
    validation: ValidationResult,
    email: WelcomeEmail,
    tasks: TaskList
) -> OnboardingLog:
    """STEP 4: Log complete onboarding"""

    print(f"📊 [STEP 4] Logging results...")

    # Determine overall status
    if not validation.is_valid:
        status = "failed"
    elif validation.warnings:
        status = "success_with_warnings"
    else:
        status = "success"

    return OnboardingLog(
        timestamp=datetime.now(),
        customer_id=customer.email,
        customer_name=f"{customer.first_name} {customer.last_name}",
        validation_result=validation,
        welcome_email=email,
        task_list=tasks,
        overall_status=status,
        notes=f"Onboarded via framework implementation"
    )
