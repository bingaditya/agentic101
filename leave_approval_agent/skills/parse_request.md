# Parse Leave Request Prompt

Extract the following information from the leave request and respond ONLY with valid JSON:

Request Text:
{request_text}

Extract:
1. employee_id: The employee's ID
2. leave_type: Type of leave (vacation, sick_leave, personal, etc.)
3. start_date: Start date (YYYY-MM-DD format)
4. end_date: End date (YYYY-MM-DD format)
5. days_requested: Number of days
6. reason: Reason for leave

Respond ONLY with this JSON structure, no other text:
```json
{{
    "employee_id": "...",
    "leave_type": "...",
    "start_date": "...",
    "end_date": "...",
    "days_requested": 0,
    "reason": "..."
}}
```
