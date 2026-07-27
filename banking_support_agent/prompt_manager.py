import json
from pathlib import Path
from typing import Dict, Optional

class PromptManager:
    """Manages versioned prompt library for banking scenarios"""

    def __init__(self, library_path: str = None):
        if library_path is None:
            # Use script directory + prompts folder
            script_dir = Path(__file__).parent
            library_path = script_dir / "prompts" / "prompt_library.json"

        self.library_path = Path(library_path)
        self.library = self._load_library()

    def _load_library(self) -> Dict:
        """Load prompt library from JSON file"""
        try:
            with open(self.library_path, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ Prompt library not found at {self.library_path}")
            return {}

    def get_version(self) -> str:
        """Get library version"""
        return self.library.get("version", "Unknown")

    def list_scenarios(self) -> list:
        """List all available scenarios"""
        return list(self.library.get("scenarios", {}).keys())

    def get_scenario(self, scenario_id: str) -> Optional[Dict]:
        """Get a specific scenario by ID"""
        scenarios = self.library.get("scenarios", {})
        return scenarios.get(scenario_id)

    def get_system_prompt(self, scenario_id: str) -> str:
        """Get system prompt for a scenario"""
        scenario = self.get_scenario(scenario_id)
        return scenario.get("system_prompt", "") if scenario else ""

    def get_confidence_threshold(self, scenario_id: str) -> float:
        """Get confidence threshold for a scenario"""
        scenario = self.get_scenario(scenario_id)
        return scenario.get("confidence_threshold", 0.5) if scenario else 0.5

    def get_scenario_info(self, scenario_id: str) -> Dict:
        """Get full scenario information"""
        scenario = self.get_scenario(scenario_id)
        if not scenario:
            return {"error": f"Scenario {scenario_id} not found"}
        return {
            "name": scenario.get("name"),
            "description": scenario.get("description"),
            "system_prompt": scenario.get("system_prompt"),
            "key_information": scenario.get("key_information", []),
            "safety_checks": scenario.get("safety_checks", []),
            "confidence_threshold": scenario.get("confidence_threshold")
        }

    def display_library(self):
        """Display all scenarios in the library"""
        print("\n" + "="*70)
        print(f"📚 BANKING SUPPORT PROMPT LIBRARY - v{self.get_version()}")
        print("="*70)

        scenarios = self.library.get("scenarios", {})
        for scenario_id, scenario in scenarios.items():
            print(f"\n📋 {scenario.get('name')}")
            print(f"   ID: {scenario_id}")
            print(f"   Description: {scenario.get('description')}")
            print(f"   Confidence Threshold: {scenario.get('confidence_threshold')}")
            print(f"   Examples:")
            for example in scenario.get("example_queries", [])[:2]:
                print(f"     - {example}")


# Test the prompt manager
if __name__ == "__main__":
    pm = PromptManager()

    print(f"✅ Library loaded successfully (v{pm.get_version()})")
    print(f"\n📊 Available scenarios: {', '.join(pm.list_scenarios())}")

    # Display full library
    pm.display_library()

    # Get specific scenario
    print("\n" + "="*70)
    print("🔍 EXAMPLE: Balance Inquiry Scenario")
    print("="*70)
    balance_scenario = pm.get_scenario_info("balance_inquiry")
    print(f"Name: {balance_scenario['name']}")
    print(f"System Prompt: {balance_scenario['system_prompt']}")
    print(f"Confidence Threshold: {balance_scenario['confidence_threshold']}")
