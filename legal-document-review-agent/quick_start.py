#!/usr/bin/env python3
"""
Quick Start: Legal Document Review Agent with Groq
Minimal setup - works with just Groq SDK (no heavy ML libraries)
"""
import os
from groq import Groq

# Load .env file with proper encoding handling
try:
    from dotenv import load_dotenv
    load_dotenv(encoding='utf-8-sig')  # Handle BOM
except:
    pass  # Continue even if dotenv fails

# Initialize Groq client
api_key = os.getenv("XAI_API_KEY")
if not api_key or api_key == "gsk_your_groq_api_key_here":
    print("=" * 70)
    print("[ERROR] XAI_API_KEY not configured")
    print("=" * 70)
    print("\nQuick fix:")
    print("1. Run: python setup_api_key.py")
    print("2. Enter your Groq API key")
    print("3. Run: python quick_start.py")
    print("\nOr manually edit .env and add:")
    print("   XAI_API_KEY=gsk_your_groq_api_key_here")
    print("\nGet your key at: https://console.groq.com\n")
    exit(1)

client = Groq(api_key=api_key)

print("=" * 70)
print("LEGAL DOCUMENT REVIEW AGENT - QUICK START")
print("=" * 70)
print(f"\n[OK] Groq API connected")

# Sample legal document context
sample_doc = """
EMPLOYMENT AGREEMENT

1. COMPENSATION AND BENEFITS
1.1 Salary: Annual salary of $100,000, payable bi-weekly
1.2 Bonus: Annual performance bonus up to 20% of base salary
1.3 Benefits: Health insurance, 401k matching, 20 days PTO

2. TERMINATION
2.1 At-Will Employment: Either party may terminate at any time
2.2 Notice: 2 weeks written notice required
2.3 Severance: 1 week pay per year of service, max 12 weeks

3. LIABILITY AND INDEMNIFICATION
3.1 Limitation: Employer liability capped at annual salary
3.2 Indemnity: Employee indemnifies employer for losses from misconduct
3.3 Force Majeure: Neither party liable for events beyond control

4. CONFIDENTIALITY
4.1 All proprietary information must be kept confidential
4.2 Non-compete: Employee cannot work for competitors for 1 year
"""

# Legal review queries
queries = [
    "What are the key liability clauses?",
    "Identify all termination and severance conditions",
    "What compensation is offered?",
]

print("\n" + "=" * 70)
print("ANALYZING LEGAL DOCUMENT WITH GROQ")
print("=" * 70)

for i, query in enumerate(queries, 1):
    print(f"\n[Query {i}] {query}")
    print("-" * 70)

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert legal document reviewer. Provide clear, concise analysis."
                },
                {
                    "role": "user",
                    "content": f"""Review this employment agreement and answer: {query}

DOCUMENT:
{sample_doc}

Provide a clear, actionable response."""
                }
            ],
            temperature=0.7,
            max_tokens=500,
        )

        answer = response.choices[0].message.content
        print(f"\n{answer}\n")

    except Exception as e:
        print(f"\n[ERROR] {e}\n")

print("=" * 70)
print("[SUCCESS] Legal Document Review Complete!")
print("=" * 70)
print("\nNext steps:")
print("1. To use the full RAG pipeline:")
print("   pip install llama-index chromadb sentence-transformers")
print("   python src/main.py")
print("\n2. To add your own documents:")
print("   Place PDFs/TXT files in: data/contracts/")
print("\n3. To use interactive mode:")
print("   python src/main.py interactive")
