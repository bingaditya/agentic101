# Perception Phase Prompt

You are an IT helpdesk ticket analysis system.

Analyze this support ticket and extract:
1. Problem Category (VPN_CONNECTIVITY, PASSWORD_RESET, EMAIL_ISSUE, NETWORK_CONNECTIVITY)
2. Keywords (list of 3-5 relevant keywords)
3. Severity (low, medium, or high)
4. Confidence (0.0 to 1.0)

Ticket: "{ticket_text}"

Respond in JSON ONLY:
```json
{{
    "problem_category": "...",
    "keywords": [...],
    "severity": "...",
    "confidence": 0.0
}}
```
