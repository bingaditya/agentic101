"""
Example Usage: PMO Project Status Agent
Shows different ways to use the agent
"""
from pmo_agent import PMOProjectStatusAgent
import json

def example_1_basic_report():
    """Generate basic project status report"""
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Basic Status Report")
    print("=" * 70)

    agent = PMOProjectStatusAgent()
    report = agent.generate_status_report(
        project_id="Project Alpha",
        sprint_id="Sprint-25",
        calendar_id="team-calendar@company.com"
    )
    print(report)


def example_2_individual_tools():
    """Call individual tools separately"""
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Individual Tool Calls")
    print("=" * 70)

    agent = PMOProjectStatusAgent()

    print("\n[1] Sprint Burndown:")
    burndown = agent.get_sprint_burndown("Project Alpha", "Sprint-25")
    print(json.dumps(burndown, indent=2))

    print("\n[2] Milestone Dates:")
    milestones = agent.get_milestone_dates("team-calendar@company.com")
    print(json.dumps(milestones, indent=2))

    print("\n[3] Risk Register:")
    risks = agent.get_risk_register("Project Alpha", risk_level="HIGH")
    print(json.dumps(risks, indent=2))


def example_3_multiple_projects():
    """Generate reports for multiple projects"""
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Multiple Projects")
    print("=" * 70)

    agent = PMOProjectStatusAgent()

    projects = [
        ("Project Alpha", "Sprint-25", "alpha-calendar@company.com"),
        ("Project Beta", "Sprint-24", "beta-calendar@company.com"),
        ("Project Gamma", "Sprint-23", "gamma-calendar@company.com"),
    ]

    for project_id, sprint_id, calendar_id in projects:
        print(f"\n--- {project_id} ---")
        analysis = agent.analyze_project_status(project_id, sprint_id, calendar_id)
        print(f"Health: {analysis['analysis'][:200]}...")


def example_4_error_handling():
    """Demonstrate fallback behavior on API errors"""
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Error Handling & Fallback")
    print("=" * 70)

    agent = PMOProjectStatusAgent()

    print("\n[Simulating API failures...]")
    print("\nIf Azure DevOps API fails:")
    print("  ✓ Fallback: Use cached sprint data from 1hr ago")
    print("  ✓ Report: Will show 'Using cached data' indicator")

    print("\nIf Microsoft Graph API fails:")
    print("  ✓ Fallback: Skip milestone check")
    print("  ✓ Report: Continue with burndown + risks only")

    print("\nIf Dataverse fails:")
    print("  ✓ Fallback: Use cached risk register")
    print("  ✓ Report: Include known risks from cache")

    # Show example
    print("\n[Generating report with fallback simulation...]")
    report = agent.generate_status_report(
        project_id="Project Delta",
        sprint_id="Sprint-26",
        calendar_id="delta-calendar@company.com"
    )
    print(report)


def example_5_custom_analysis():
    """Custom analysis beyond tool calls"""
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Custom Analysis")
    print("=" * 70)

    agent = PMOProjectStatusAgent()

    # Get data
    burndown = agent.get_sprint_burndown("Project Alpha", "Sprint-25")
    milestones = agent.get_milestone_dates("team-calendar@company.com")
    risks = agent.get_risk_register("Project Alpha")

    # Custom processing
    completion = burndown['data']['completed_work'] / burndown['data']['total_work'] * 100
    high_risks = risks['data']['high_risks']

    print(f"\nCustom Metrics:")
    print(f"  Completion Rate: {completion:.1f}%")
    print(f"  High-Risk Count: {high_risks}")
    print(f"  Next Milestone: {milestones['data']['milestones'][0]['name']}")

    if completion < 50 and high_risks > 0:
        print(f"\n⚠️  ALERT: Low progress with high risks!")
    elif completion > 80:
        print(f"\n✓ On track - approaching sprint completion")


if __name__ == "__main__":
    print("\n╔═══════════════════════════════════════════════════════════════╗")
    print("║  PMO PROJECT STATUS AGENT - USAGE EXAMPLES                   ║")
    print("╚═══════════════════════════════════════════════════════════════╝")

    # Run examples
    example_1_basic_report()
    example_2_individual_tools()
    example_3_multiple_projects()
    example_4_error_handling()
    example_5_custom_analysis()

    print("\n" + "=" * 70)
    print("All examples completed!")
    print("=" * 70)
