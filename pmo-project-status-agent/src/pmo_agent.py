"""
PMO Project Status Agent with Grok LLM
Integrates Azure DevOps, Microsoft Graph API, and Dataverse
Uses Grok for intelligent status analysis and recommendations
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from groq import Groq
import os
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load from current or parent directory
load_dotenv(encoding='utf-8-sig')
if not os.getenv("XAI_API_KEY"):
    load_dotenv("../.env", encoding='utf-8-sig')

# Sample cached data for fallback
CACHED_SPRINT_DATA = {
    "sprint_id": "Sprint-25",
    "project": "Project Alpha",
    "total_work": 100,
    "completed": 65,
    "remaining": 35,
    "velocity": 15,
    "days_remaining": 3,
    "on_track": True,
    "timestamp": datetime.now().isoformat()
}

CACHED_MILESTONES = [
    {"date": "2026-08-15", "name": "Phase 1 Complete", "status": "On Track"},
    {"date": "2026-09-30", "name": "UAT Ready", "status": "At Risk"},
    {"date": "2026-10-31", "name": "Go Live", "status": "Monitoring"}
]

CACHED_RISKS = [
    {"id": "R1", "description": "Resource shortage", "level": "HIGH", "mitigation": "Approved new hire"},
    {"id": "R2", "description": "Third-party API delays", "level": "MEDIUM", "mitigation": "Using backup API"},
    {"id": "R3", "description": "Schedule pressure", "level": "MEDIUM", "mitigation": "Overtime approved"}
]


class PMOProjectStatusAgent:
    """Project Status Agent powered by Grok"""

    def __init__(self):
        self.api_key = os.getenv("XAI_API_KEY")
        if not self.api_key:
            logger.warning("No XAI_API_KEY. Using demo mode.")
            self.demo_mode = True
        else:
            self.demo_mode = False
            self.client = Groq(api_key=self.api_key)

        self.tools = self._load_tool_schemas()

    def _load_tool_schemas(self) -> List[Dict]:
        """Load tool schemas from JSON"""
        import os
        schema_path = os.path.join(os.path.dirname(__file__), "..", "tool_schemas.json")
        with open(schema_path) as f:
            schemas = json.load(f)
        return schemas["tools"]

    def get_sprint_burndown(self, project_id: str, sprint_id: str, **kwargs) -> Dict[str, Any]:
        """Fetch sprint burndown (simulated)"""
        logger.info(f"Fetching burndown for {project_id}/{sprint_id}")

        try:
            # In production: Call Power Automate flow → Azure DevOps API
            # For demo: Return simulated data
            return {
                "status": "success",
                "data": {
                    "sprint": sprint_id,
                    "project": project_id,
                    "completed_work": 65,
                    "total_work": 100,
                    "remaining": 35,
                    "completion_percentage": 65,
                    "velocity": 15,
                    "days_remaining": 3,
                    "on_track": True,
                    "trend": "positive"
                }
            }
        except Exception as e:
            logger.error(f"DevOps API error: {e}")
            return {
                "status": "error",
                "fallback": True,
                "message": "Using cached sprint data",
                "data": CACHED_SPRINT_DATA
            }

    def get_milestone_dates(self, calendar_id: str, **kwargs) -> Dict[str, Any]:
        """Fetch milestone dates (simulated)"""
        logger.info(f"Fetching milestones from {calendar_id}")

        try:
            # In production: Call Microsoft Graph API
            days_ahead = kwargs.get('days_ahead', 30)
            return {
                "status": "success",
                "data": {
                    "calendar": calendar_id,
                    "milestones": [
                        {"date": "2026-08-15", "name": "Phase 1 Complete", "status": "On Track", "days_until": 19},
                        {"date": "2026-09-30", "name": "UAT Ready", "status": "At Risk", "days_until": 65},
                        {"date": "2026-10-31", "name": "Go Live", "status": "Monitoring", "days_until": 96}
                    ],
                    "critical_milestone": "Phase 1 Complete (Aug 15)"
                }
            }
        except Exception as e:
            logger.error(f"Graph API error: {e}")
            return {
                "status": "error",
                "fallback": True,
                "message": "Using cached milestone data",
                "data": {"milestones": CACHED_MILESTONES}
            }

    def get_risk_register(self, project_id: str, **kwargs) -> Dict[str, Any]:
        """Fetch risk register (simulated)"""
        logger.info(f"Fetching risks for {project_id}")

        try:
            # In production: Call Dataverse custom action
            risk_level = kwargs.get('risk_level')
            risks = CACHED_RISKS

            if risk_level:
                risks = [r for r in risks if r["level"] == risk_level]

            return {
                "status": "success",
                "data": {
                    "project": project_id,
                    "total_risks": len(risks),
                    "high_risks": sum(1 for r in risks if r["level"] == "HIGH"),
                    "risks": risks
                }
            }
        except Exception as e:
            logger.error(f"Dataverse error: {e}")
            return {
                "status": "error",
                "fallback": True,
                "message": "Using cached risk data",
                "data": {"risks": CACHED_RISKS}
            }

    def analyze_project_status(self, project_id: str, sprint_id: str, calendar_id: str) -> Dict[str, Any]:
        """Analyze complete project status using Grok"""
        logger.info(f"Analyzing status for {project_id}")

        # Gather data from all sources
        burndown = self.get_sprint_burndown(project_id, sprint_id)
        milestones = self.get_milestone_dates(calendar_id)
        risks = self.get_risk_register(project_id)

        # Prepare context for Grok
        context = f"""
PROJECT STATUS REPORT - {datetime.now().strftime('%Y-%m-%d %H:%M')}

SPRINT BURNDOWN:
- Completion: {burndown['data'].get('completed_work', 'N/A')}/{burndown['data'].get('total_work', 'N/A')} tasks
- Percentage: {burndown['data'].get('completion_percentage', 'N/A')}%
- Days Remaining: {burndown['data'].get('days_remaining', 'N/A')}
- Status: {'On Track' if burndown['data'].get('on_track') else 'At Risk'}
- Trend: {burndown['data'].get('trend', 'Unknown')}

MILESTONES:
{json.dumps(milestones['data'].get('milestones', []), indent=2)}

RISK REGISTER:
- Total Risks: {risks['data'].get('total_risks', 0)}
- High Risk Items: {risks['data'].get('high_risks', 0)}
- Active Risks:
{json.dumps(risks['data'].get('risks', []), indent=2)}

FALLBACK STATUS:
- Burndown: {'Using cached data' if burndown.get('fallback') else 'Live'}
- Milestones: {'Using cached data' if milestones.get('fallback') else 'Live'}
- Risks: {'Using cached data' if risks.get('fallback') else 'Live'}
"""

        if self.demo_mode:
            return self._generate_demo_analysis(context, project_id)
        else:
            return self._call_grok_analysis(context, project_id)

    def _call_grok_analysis(self, context: str, project_id: str) -> Dict[str, Any]:
        """Call Grok for intelligent analysis"""
        logger.info("Calling Grok for analysis")

        prompt = f"""You are a PMO (Project Management Office) expert. Analyze this project status:

{context}

Provide:
1. Overall Health Score (1-10)
2. Key Status Summary (3 sentences)
3. Top 3 Risks & Mitigation
4. Immediate Actions Required
5. Milestone Confidence (High/Medium/Low)

Format your response clearly with headers."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a PMO expert providing project status analysis."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000,
            )

            analysis = response.choices[0].message.content

            return {
                "status": "success",
                "project_id": project_id,
                "analysis": analysis,
                "timestamp": datetime.now().isoformat(),
                "model": "llama-3.3-70b-versatile"
            }

        except Exception as e:
            logger.error(f"Grok error: {e}")
            return self._generate_demo_analysis(context, project_id)

    def _generate_demo_analysis(self, context: str, project_id: str) -> Dict[str, Any]:
        """Generate demo analysis when Grok unavailable"""
        return {
            "status": "demo",
            "project_id": project_id,
            "analysis": """
OVERALL HEALTH SCORE: 7/10 (Moderate)

STATUS SUMMARY:
Project Alpha is progressing on schedule with 65% sprint completion. Phase 1
is tracking to complete on August 15th. Resource shortage risk is managed but
requires monitoring through next sprint.

TOP 3 RISKS & MITIGATION:
1. Resource Shortage (HIGH) - New hire approved, starting next week
2. Third-party API Delays (MEDIUM) - Backup API implemented, testing ongoing
3. Schedule Pressure (MEDIUM) - Overtime budget approved for critical path

IMMEDIATE ACTIONS:
* Complete Phase 1 testing by Aug 12 (3 days)
* Onboard new resource for UAT phase
* Confirm backup API stability with vendor

MILESTONE CONFIDENCE: MEDIUM
* Phase 1: HIGH confidence (on track)
* UAT: MEDIUM confidence (at risk)
* Go Live: MEDIUM confidence (monitoring)
""",
            "timestamp": datetime.now().isoformat(),
            "mode": "demo"
        }

    def generate_status_report(self, project_id: str, sprint_id: str, calendar_id: str) -> str:
        """Generate complete status report"""
        logger.info(f"Generating report for {project_id}")

        analysis = self.analyze_project_status(project_id, sprint_id, calendar_id)

        report = f"""
===================================================================
              PMO PROJECT STATUS REPORT
===================================================================

Project: {project_id}
Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Status Mode: {analysis.get('mode', 'live').upper()}

-------------------------------------------------------------------

{analysis.get('analysis', 'No analysis available')}

-------------------------------------------------------------------
Report Generated by PMO Status Agent powered by Grok
"""
        return report


def main():
    """Demo: Generate project status report"""
    agent = PMOProjectStatusAgent()

    print("=" * 70)
    print("PMO PROJECT STATUS AGENT - GROK POWERED")
    print("=" * 70)
    print(f"\nInitialized: {'Live (Grok API)' if not agent.demo_mode else 'Demo Mode'}")
    print("\nGenerating status report...")
    print("-" * 70)

    # Example: Analyze Project Alpha, Sprint 25
    report = agent.generate_status_report(
        project_id="Project Alpha",
        sprint_id="Sprint-25",
        calendar_id="team-calendar@company.com"
    )

    print(report)
    print("=" * 70)


if __name__ == "__main__":
    main()
