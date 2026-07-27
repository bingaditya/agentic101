# 🛒 Procurement Approval System - 3-Agent Architecture

A lightweight multi-agent procurement system using Grok LLM that automates purchase request approval through policy compliance checking.

## 🎯 What It Does

Processes purchase requests through 3 specialized agents:

```
Natural Language Request
         ↓
    [Agent 1: Intake]  → Extract vendor, amount, category
         ↓
    [Agent 2: Policy]  → Check procurement rules
         ↓
 [Agent 3: Orchestrator] → Route & approve decision
         ↓
    CSV Approval Log
```

## 👥 Three Agents

### Agent 1: Intake Agent
**Role:** Extract structured data from natural language

**Input:** "Purchase laptops from Dell for $3,500"

**Output:**
```json
{
  "vendor_name": "Dell",
  "amount": 3500,
  "category": "IT",
  "description": "Purchase laptops"
}
```

### Agent 2: Policy Agent
**Role:** Check against procurement rules

**Rules Stored:** Local JSON policy database
- IT purchases >$10K need 3 quotes
- Software licenses need certification
- Office supplies <$500 auto-approved
- Consulting >$5K needs CFO approval

**Output:**
```json
{
  "violations": ["IT >$10K needs 3 quotes"],
  "required_approvals": ["Manager"],
  "analysis": "Matches policy with exceptions"
}
```

### Agent 3: Approval Orchestrator
**Role:** Route and make approval decision

**Routing Logic:**
- <$500 → AUTO_APPROVED
- $500-$5K → PENDING_MANAGER
- >$5K → PENDING_CFO

**Output:** Approval record logged to CSV

## 🚀 Quick Start

### 1. Run System
```bash
cd procurement-system
python src/procurement_agents.py
```

### 2. See Output
```
PROCUREMENT APPROVAL SYSTEM - 3-AGENT ARCHITECTURE
===================================================

Mode: Live (Grok API)

[REQUEST REQ-20260728002934] Processing: Purchase laptops for new hires from Dell, $3,500...
  [Intake] Vendor: Dell, Amount: $3,500.00, Category: IT
  [Policy] Violations: []
  [Decision] PENDING_MANAGER - Manager Review Required

[REQUEST REQ-20260728002935] Processing: Office supplies order, $150...
  [Intake] Vendor: Office Depot, Amount: $150.00, Category: Office Supplies
  [Policy] Violations: []
  [Decision] AUTO_APPROVED - System

APPROVAL LOG (logs/approval_log.csv)
====================================

request_id,timestamp,vendor,amount,category,decision,approver
REQ-20260728002934,2026-07-28T00:29:34.123456,Dell,$3,500.00,IT,PENDING_MANAGER,Manager Review Required
REQ-20260728002935,2026-07-28T00:29:35.456789,Office Depot,$150.00,Office Supplies,AUTO_APPROVED,System
```

## 📋 Key Features

✅ **3-Agent Architecture** - Intake, Policy, Orchestrator
✅ **Natural Language Input** - "Buy X from Y for $Z"
✅ **Policy Rules** - JSON-based procurement policies
✅ **Smart Routing** - Auto/Manager/CFO based on amount
✅ **CSV Logging** - All decisions logged for audit trail
✅ **Grok LLM** - Intelligent extraction and analysis
✅ **Demo Mode** - Works without API key

## 📁 Files

```
procurement-system/
├── src/
│   └── procurement_agents.py    ← Main system
├── data/
│   └── procurement_policies.json ← Policy rules
├── logs/
│   └── approval_log.csv          ← Decision audit trail
├── .env.example
└── README.md
```

## ⚙️ Configuration

### Approval Thresholds
Edit `data/procurement_policies.json`:
```json
{
  "approval_thresholds": {
    "auto_approve": 500,      // <$500 auto-approved
    "manager_approve": 5000,  // $500-5K needs manager
    "cfo_approve": 999999     // >$5K needs CFO
  }
}
```

### Add Policies
Add rules to `data/procurement_policies.json`:
```json
{
  "id": "P007",
  "category": "Marketing",
  "rule": "Marketing campaigns over $20K need director approval",
  "threshold": 20000,
  "requirement": "director_approval"
}
```

## 💡 How It Works

### Step 1: Intake Agent Extracts Details
```python
# Input
"I need to buy software licenses from Adobe for $2,500"

# Agent 1 output
vendor="Adobe"
amount=2500
category="IT"
```

### Step 2: Policy Agent Checks Rules
```python
# Agent 2 checks:
- Is this category in policies? YES (IT)
- Does amount exceed threshold? YES ($2,500 > $1,000)
- What policy applies? "Software licenses require vendor certification"
```

### Step 3: Orchestrator Routes Decision
```python
# Agent 3 logic:
if amount < 500:
    decision = "AUTO_APPROVED"
elif amount < 5000:
    decision = "PENDING_MANAGER"  # <- This case
else:
    decision = "PENDING_CFO"
```

## 📊 Example Scenarios

### Scenario 1: Small Purchase
```
Request: "Office supplies, $150"
Decision: AUTO_APPROVED (under $500)
Time: Immediate
```

### Scenario 2: Mid-Range Purchase
```
Request: "Laptops from Dell, $3,500"
Decision: PENDING_MANAGER ($500-$5K)
Requires: Manager email approval
```

### Scenario 3: Large Purchase
```
Request: "Consulting from McKinsey, $50,000"
Decision: PENDING_CFO (over $5K)
Requires: CFO sign-off + Board review
Violations: "Consulting >$5K needs CFO approval"
```

## 🔧 Agent Communication

Agents communicate through structured data:

```
Intake Agent Output → Policy Agent Input
     ↓
 Policy Agent Output → Orchestrator Input
     ↓
Orchestrator Output → CSV Log
```

This is the **Supervisor-Worker pattern** - Orchestrator aggregates signals from Intake and Policy.

## 📈 Audit Trail

All decisions logged to `logs/approval_log.csv`:

| request_id | timestamp | vendor | amount | category | decision | approver |
|-----------|-----------|--------|--------|----------|----------|----------|
| REQ-20260728001 | 2026-07-28T... | Dell | $3,500 | IT | PENDING_MANAGER | Manager |
| REQ-20260728002 | 2026-07-28T... | Supplies Co | $150 | Office | AUTO_APPROVED | System |

## 🎓 Learning Path

1. **Understand 3-Agent Pattern** - Read main function
2. **Trace Request Flow** - Follow `process_request()` method
3. **Modify Policies** - Edit `procurement_policies.json`
4. **Add New Agent** - Extend with custom approval logic

## 🚀 Next Steps

### Immediate
- Run `python src/procurement_agents.py`
- Review generated `logs/approval_log.csv`
- Test with custom requests

### Short Term
- Add vendor database (SQLite)
- Integrate with email for manager approval
- Add cost center validation

### Production
- Replace Grok with your LLM
- Connect to ERP system
- Add digital signatures
- Implement workflow notifications

## 💰 Cost

- **Per Request:** $0.01-0.05 (Grok API)
- **Monthly (1000 requests):** $10-50
- **vs Enterprise:** 50-100x cheaper

## ✨ Key Benefits

✅ **Fast** - Seconds per request
✅ **Scalable** - Handles 1000s of requests
✅ **Compliant** - Policy-driven decisions
✅ **Auditable** - Full approval log
✅ **Flexible** - Easy to modify policies

---

**Status:** ✅ Ready to Run

**Start:** `python src/procurement_agents.py`

**Cost:** $0.01-0.05 per approval decision
