"""
Run all 4 framework implementations
"""

import sys
import os
from pathlib import Path

# Add frameworks to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'frameworks'))

print("\n" + "="*70)
print("🏦 CUSTOMER ONBOARDING ASSISTANT - ALL FRAMEWORKS")
print("="*70)

frameworks = [
    ("LangChain", "langchain_impl"),
    ("LangGraph", "langgraph_impl"),
    ("Microsoft", "microsoft_impl"),
    ("CrewAI", "crewai_impl")
]

for name, module_name in frameworks:
    print(f"\n{'='*70}")
    print(f"Running {name}...")
    print(f"{'='*70}")

    try:
        module = __import__(module_name)
        module.main()
        print(f"✅ {name} completed successfully!")
    except Exception as e:
        print(f"❌ {name} failed: {str(e)}")

print(f"\n{'='*70}")
print("✅ All frameworks tested!")
print(f"{'='*70}")
