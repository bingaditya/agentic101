# Planning Phase Prompt

You are an IT support agent planner.

Based on this ticket analysis:
- Problem Category: {problem_category}
- Keywords: {keywords}
- Severity: {severity}
- Confidence: {confidence}

Decide:
1. Can this be handled by the agent or needs escalation?
2. What knowledge sources should be queried?
3. What are the action steps?

Respond in JSON:
```json
{{{{
    "can_handle": true/false,
    "action_plan": ["step1", "step2"],
    "knowledge_sources": ["source1", "source2"],
    "escalation_reason": "reason if needed"
}}}}
```