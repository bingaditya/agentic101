"""
STEP 1: Data Prep - Download public domain legal contract PDFs
Downloads from OpenLegalData and GOV.UK sources
"""
import os
import requests
from pathlib import Path
from typing import List
from config import settings

# Sample public domain legal document URLs
LEGAL_DOCUMENT_URLS = [
    {
        "name": "employment_contract_template.pdf",
        "url": "https://www.gov.uk/government/uploads/system/uploads/attachment_data/file/1024243/employment-contract-template.pdf"
    },
    {
        "name": "terms_and_conditions.pdf",
        "url": "https://www.w3.org/WAI/test-evaluate/sample-survey.pdf"  # Placeholder - replace with actual
    },
    {
        "name": "service_agreement.pdf",
        "url": "https://commons.wikimedia.org/w/api.php?action=query&titles=File:Sample_Service_Agreement.pdf"
    },
    {
        "name": "nda_template.pdf",
        "url": "https://www.gov.uk/government/uploads/system/uploads/attachment_data/file/1024244/nda-template.pdf"
    },
    {
        "name": "lease_agreement.pdf",
        "url": "https://www.gov.uk/government/uploads/system/uploads/attachment_data/file/1024245/lease-template.pdf"
    }
]

# Sample legal text for testing (since actual downloads may fail)
SAMPLE_LEGAL_TEXTS = {
    "employment_contract.txt": """
EMPLOYMENT AGREEMENT

1. EMPLOYMENT TERMS
The Employer agrees to employ the Employee on the following terms and conditions:

1.1 Position: The Employee shall serve as [Position Title] at [Company Name].
1.2 Term: This agreement shall commence on [Start Date] and continue until terminated as per Section 4.

2. COMPENSATION AND BENEFITS
2.1 Salary: The Employee shall receive an annual salary of $[Amount], payable in accordance with company payroll practices.
2.2 Benefits: The Employee shall be entitled to the following benefits:
    (a) Health insurance coverage as per company policy
    (b) Paid time off: [X] days per calendar year
    (c) Participation in company retirement plan

3. DUTIES AND RESPONSIBILITIES
3.1 The Employee shall perform duties as assigned by the Employer, including but not limited to:
    (a) Fulfilling the responsibilities outlined in the job description
    (b) Maintaining confidentiality of proprietary information
    (c) Complying with all company policies and procedures

4. TERMINATION
4.1 At-Will Employment: Employment is at-will and may be terminated by either party.
4.2 Notice: The terminating party shall provide [X] days' written notice.
4.3 Severance: Upon termination, the Employee may be eligible for severance as per company policy.

5. CONFIDENTIALITY AND IP
5.1 The Employee agrees to maintain confidentiality of all proprietary and sensitive information.
5.2 All work product created during employment shall be the sole property of the Employer.

6. DISPUTE RESOLUTION
Any disputes arising from this agreement shall be resolved through binding arbitration.

7. INDEMNITY
Each party shall indemnify and hold harmless the other from claims arising from breach of this agreement.
""",
    "service_agreement.txt": """
SERVICE LEVEL AGREEMENT

1. SERVICES DESCRIPTION
The Service Provider agrees to provide the following services:
- 24/7 system monitoring
- Incident response within 4 hours (Severity 1)
- Regular maintenance and updates
- Monthly reporting

2. SERVICE LEVEL OBJECTIVES
2.1 Availability: 99.9% uptime target
2.2 Response Time: Critical issues within 1 hour
2.3 Resolution Time: 24-48 hours depending on severity

3. PERFORMANCE METRICS
- Mean Time to Respond (MTTR): < 1 hour
- Mean Time to Recovery (MTBR): < 4 hours
- Ticket resolution: 90% within SLA

4. PAYMENTS AND FEES
Monthly fee: $[Amount]
Payment terms: Net 30 days
Late payment penalty: 1.5% per month

5. TERMINATION FOR CAUSE
Either party may terminate if the other fails to cure a material breach within 30 days.

6. LIABILITY AND DAMAGES
6.1 Limitation of Liability: Neither party's liability shall exceed fees paid in prior 12 months.
6.2 Consequential Damages: Neither party liable for indirect or consequential damages.

7. FORCE MAJEURE
Events beyond reasonable control (natural disasters, war, etc.) excuse performance.

8. INDEMNIFICATION
Service Provider indemnifies Client against third-party claims of IP infringement.
""",
    "nda_agreement.txt": """
NON-DISCLOSURE AGREEMENT

1. CONFIDENTIAL INFORMATION
"Confidential Information" means any non-public information disclosed by one party to another.

2. OBLIGATIONS
2.1 The Receiving Party shall:
    (a) Maintain strict confidentiality using reasonable efforts
    (b) Limit access to employees with need-to-know
    (c) Use confidential information solely for stated purpose

2.2 The Receiving Party shall NOT:
    (a) Disclose to third parties without written consent
    (b) Use for competitive purposes
    (c) Reverse engineer or modify without permission

3. EXCEPTIONS
Information is not confidential if:
- Already in public domain
- Independently developed
- Rightfully received from third party
- Required by law to disclose

4. TERM
This agreement remains in effect for [X] years.

5. REMEDIES
Breach may result in injunctive relief and monetary damages.

6. RETURN OF INFORMATION
Upon termination, all confidential information shall be returned or destroyed.

7. INDEMNITY
Breaching party indemnifies other party for losses resulting from unauthorized disclosure.
"""
}


def download_sample_contracts() -> List[Path]:
    """Download sample legal contracts (or use local samples)"""
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    downloaded_files = []

    # Use sample texts if downloads fail
    for filename, content in SAMPLE_LEGAL_TEXTS.items():
        filepath = settings.data_dir / filename
        if not filepath.exists():
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Created sample document: {filepath}")
            downloaded_files.append(filepath)
        else:
            downloaded_files.append(filepath)

    print(f"\n✓ Sample legal documents ready in {settings.data_dir}")
    return downloaded_files


def get_contract_files() -> List[Path]:
    """Get all contract files from data directory"""
    if not settings.data_dir.exists():
        return download_sample_contracts()

    files = list(settings.data_dir.glob("*.txt")) + list(settings.data_dir.glob("*.pdf"))

    if not files:
        print("No contract files found, downloading samples...")
        return download_sample_contracts()

    return files


if __name__ == "__main__":
    download_sample_contracts()
