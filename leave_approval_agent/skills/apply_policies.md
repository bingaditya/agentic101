# Apply Leave Policies Prompt

Analyze the leave request against company policies using Chain-of-Thought reasoning:

LEAVE REQUEST DETAILS:
- Days Requested: {days_requested}
- Leave Balance Status: {balance_status}
- Policy Applied: {policy_name}
- Policy Requires Approval: {requires_approval}
- Team Availability: {team_status}

COMPANY LEAVE POLICIES:
1. ≤3 days: Auto-approve if balance sufficient
2. 4-5 days: Auto-approve if team ok
3. 6-10 days: Requires manager approval
4. >10 days: Requires HR director approval

DECISION LOGIC:
Step 1: Is balance sufficient? Check if balance_status is 'approved'
Step 2: Is team available? Check if team_status is 'approved'
Step 3: Does policy allow auto-approval? Check requires_approval flag

Your task:
- If days_requested <= 5 AND balance sufficient AND team ok → APPROVE
- If days_requested > 5 AND requires approval → HUMAN_REVIEW
- Otherwise → Provide reasoning

Respond with ONLY one word:
- APPROVE (for auto-approval)
- HUMAN_REVIEW (for human approval needed)
