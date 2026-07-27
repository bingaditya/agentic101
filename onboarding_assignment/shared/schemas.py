"""
Shared schemas for Customer Onboarding Assistant
Used by all 4 frameworks - ensures consistent input/output
"""

from pydantic import BaseModel, field_validator
from typing import List, Optional, Literal
from datetime import datetime
from enum import Enum


# ==========================================
# INPUT SCHEMA
# ==========================================

class CustomerInput(BaseModel):
    """Customer data for onboarding"""

    first_name: str
    last_name: str
    email: str
    phone: str
    street_address: str
    city: str
    state: str
    zip_code: str
    country: str = "USA"
    account_type: Literal["checking", "savings", "business"]
    initial_deposit: float

    # Optional
    date_of_birth: Optional[str] = None
    employment_status: Optional[str] = None

    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        if '@' not in v or '.' not in v.split('@')[-1]:
            raise ValueError("Invalid email format")
        return v

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        digits = ''.join(filter(str.isdigit, v))
        if len(digits) < 10:
            raise ValueError("Phone must have at least 10 digits")
        return v

    @field_validator('initial_deposit')
    @classmethod
    def validate_deposit(cls, v):
        if v < 0:
            raise ValueError("Deposit cannot be negative")
        return v


# ==========================================
# OUTPUT SCHEMAS
# ==========================================

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ValidationResult(BaseModel):
    """Customer validation result"""
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []
    risk_level: RiskLevel
    risk_score: float


class WelcomeEmail(BaseModel):
    """Generated welcome email"""
    subject: str
    body: str
    tone: Literal["professional", "friendly", "formal"]
    personalization_level: Literal["basic", "detailed"]
    has_fabricated_offers: bool
    has_pii: bool


class OnboardingTask(BaseModel):
    """Individual task"""
    task_id: str
    title: str
    description: str
    priority: Literal["high", "medium", "low"]
    due_days: int
    assigned_to: str
    category: Literal["kyc", "document", "communication", "system_setup"]


class TaskList(BaseModel):
    """Task list"""
    customer_id: str
    total_tasks: int
    high_priority_count: int
    tasks: List[OnboardingTask]
    estimated_completion_days: int


class OnboardingLog(BaseModel):
    """Complete onboarding result"""
    timestamp: datetime
    customer_id: str
    customer_name: str
    validation_result: ValidationResult
    welcome_email: WelcomeEmail
    task_list: TaskList
    overall_status: Literal["success", "success_with_warnings", "failed"]
    notes: str = ""


# ==========================================
# BUSINESS RULES
# ==========================================

class BusinessRules:
    """Shared business rules for all frameworks"""

    EMAIL_TONE = "professional"
    EMAIL_PERSONALIZATION = "detailed"

    PROHIBITED_PATTERNS = [
        "free",
        "exclusive offer",
        "limited time",
        "guaranteed",
        "unrealistic"
    ]

    PII_FIELDS = [
        "ssn",
        "account_number",
        "credit_card",
        "date_of_birth",
        "drivers_license"
    ]

    RISK_FACTORS = {
        "missing_kyc": 0.30,
        "high_initial_deposit": 0.20,
        "unusual_patterns": 0.25,
        "incomplete_data": 0.15,
        "suspicious_email": 0.10
    }

    DEFAULT_TASKS = [
        {
            "title": "KYC Verification",
            "description": "Complete Know Your Customer verification",
            "priority": "high",
            "due_days": 1,
            "category": "kyc"
        },
        {
            "title": "Email Confirmation",
            "description": "Confirm email address",
            "priority": "high",
            "due_days": 0,
            "category": "communication"
        },
        {
            "title": "Document Upload",
            "description": "Upload identification and proof of address",
            "priority": "high",
            "due_days": 2,
            "category": "document"
        },
        {
            "title": "Onboarding Call",
            "description": "Schedule onboarding call with relationship manager",
            "priority": "medium",
            "due_days": 3,
            "category": "communication"
        }
    ]


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def calculate_risk_score(customer: CustomerInput, errors: List[str]) -> tuple:
    """Calculate risk score and level"""

    score = 0.0

    if not customer.date_of_birth or not customer.employment_status:
        score += BusinessRules.RISK_FACTORS["missing_kyc"]

    if customer.initial_deposit > 100000:
        score += BusinessRules.RISK_FACTORS["high_initial_deposit"]

    if errors:
        score += BusinessRules.RISK_FACTORS["incomplete_data"]

    score = min(score, 1.0)

    if score >= 0.6:
        level = RiskLevel.HIGH
    elif score >= 0.3:
        level = RiskLevel.MEDIUM
    else:
        level = RiskLevel.LOW

    return score, level


def check_for_fabricated_offers(text: str) -> bool:
    """Check if text contains prohibited patterns"""
    text_lower = text.lower()
    return any(p in text_lower for p in BusinessRules.PROHIBITED_PATTERNS)


def check_for_pii(text: str) -> bool:
    """Check if text contains PII patterns"""
    import re
    patterns = [
        r'\d{3}-\d{2}-\d{4}',  # SSN
        r'\d{16}',  # Card/Account
    ]
    return any(re.search(p, text) for p in patterns)
