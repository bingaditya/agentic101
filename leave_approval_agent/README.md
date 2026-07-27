# Employee Leave Approval Workflow Agent

An intelligent HR leave request approval agent using AWS Bedrock and Chain-of-Thought reasoning.

## Architecture

```
Leave Request
    ↓
STEP 1: Parse Request (LLM)
    ↓
STEP 2: Check Leave Balance (SQLite)
    ↓
STEP 3: Check Team Availability (SQLite)
    ↓
STEP 4: Apply Policies (Chain-of-Thought LLM)
    ↓
STEP 5: Decision
    ├─ ≤5 days → AUTO-APPROVE
    └─ >5 days → HUMAN APPROVAL (Teams Adaptive Card)
```

## Features

✅ **Chain-of-Thought Reasoning**: LLM explains decision logic step-by-step  
✅ **SQLite Database**: Persistent storage for leave balance and team calendar  
✅ **Human-in-the-Loop**: >5 days triggers manager approval via Teams  
✅ **Policy Engine**: Configurable leave policies  
✅ **Team Awareness**: Checks team availability during leave period  
✅ **AWS Bedrock Integration**: Uses Claude 3 for intelligent decisions  

## Setup

### 1. Create Database
```bash
python database_setup.py
python verify_db.py
```

### 2. Configure AWS Credentials
Create `.env` file:
```env
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0
```

### 3. Install Dependencies
```bash
pip install boto3 python-dotenv
```

### 4. Run Agent
```bash
python leave_approval_agent.py
```

## Test Cases

### Test 1: 3-Day Leave (Auto-Approve)
- Employee: john.doe
- Days: 3
- Expected: ✅ AUTO-APPROVED

### Test 2: 10-Day Leave (Human Review)
- Employee: jane.smith
- Days: 10
- Expected: 📧 PENDING APPROVAL (Teams notification)

### Test 3: Insufficient Balance (Rejected)
- Employee: jane.smith
- Days: 15
- Available: 5
- Expected: ❌ REJECTED

## Workflow Phases

### Phase 1: Parse Request
- LLM extracts: employee_id, dates, duration, reason
- Uses: `skills/parse_request.md`

### Phase 2: Check Leave Balance
- Queries SQLite `leave_balance` table
- Validates: requested_days ≤ available_days

### Phase 3: Check Team Availability
- Queries SQLite `team_calendar` table
- Counts team members on leave during period

### Phase 4: Apply Policies (Chain-of-Thought)
- LLM uses logical reasoning
- Applies configurable policy rules
- Uses: `skills/apply_policies.md`

### Phase 5: Decision & Action
- **≤5 days**: AUTO-APPROVE → Update SQLite
- **>5 days**: HUMAN-REVIEW → Send Teams Adaptive Card

## Database Schema

### employees
```sql
- employee_id (PK)
- name
- email
- department
- manager
```

### leave_balance
```sql
- employee_id (FK)
- total_leaves
- used_leaves
- available_leaves
```

### team_calendar
```sql
- calendar_id (PK)
- employee_id (FK)
- leave_date
- leave_type
- status (pending/approved/rejected)
```

### leave_policies
```sql
- policy_id (PK)
- policy_name
- max_days
- min_notice_days
- requires_approval
- sprint_sensitive
```

## Integration Points

### Microsoft Teams
- Send Adaptive Cards for approval
- Webhook: `TEAMS_WEBHOOK_URL` in .env

### Dataverse (Future)
- Connect to real HR data source
- Replace SQLite with Dataverse API

### Microsoft Graph Calendar
- Check actual team calendars
- Replace mock data with real calendar

## Chain-of-Thought Example

When processing a 10-day leave request:

```
REASONING:
1. Is leave balance sufficient? YES (15 days available)
2. Is team availability acceptable? WARNING (3 members on leave)
3. Does policy allow auto-approval? NO (>5 days requires approval)

DECISION RULES:
- If days <= 3 AND balance sufficient AND team ok → AUTO-APPROVE
- If days > 5 AND requires_approval → NEED HUMAN APPROVAL ← MATCHED

FINAL: Send to HR Manager for approval
```

## Files

```
leave_approval_agent/
├── leave_approval_agent.py       (Main agent)
├── database_setup.py             (Initialize SQLite)
├── database_utils.py             (Query functions)
├── verify_db.py                  (Check database)
├── leave_management.db           (SQLite database)
├── .env                          (AWS credentials)
├── skills/
│   ├── parse_request.md          (Parse prompt)
│   └── apply_policies.md         (Policy prompt)
└── README.md                     (This file)
```

## Next Steps

1. ✅ Database setup complete
2. ✅ AWS Bedrock configured
3. ✅ Agent logic implemented
4. 🔲 **Test with sample requests**
5. 🔲 Integrate with Teams webhook
6. 🔲 Connect to real Dataverse
7. 🔲 Connect to Microsoft Graph Calendar

## Run Tests

```bash
python leave_approval_agent.py
```

Output will show:
- ✅ All 3 test cases
- 📊 Database queries
- 🤖 Bedrock LLM responses
- 📋 Policy decisions
- 📧 Human approval requests
