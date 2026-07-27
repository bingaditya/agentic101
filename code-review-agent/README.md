# 🔍 Intelligent Code Review Agent with Model Routing

A lightweight code review agent using Grok LLM with intelligent routing to 3 specialized plugins.

## 🎯 What It Does

Routes code review requests to specialized plugins based on content type:

```
Code Input
    ↓
[Router] Classifies review type
    ↓
[Plugin 1] CodeQuality  → Architecture, bugs, design
[Plugin 2] Docstring    → Documentation, clarity
[Plugin 3] Security     → Vulnerabilities, safety
    ↓
Code Review Report
```

## 👥 Three Plugins

### Plugin 1: Code Quality
**Reviews:** Architecture, design patterns, bugs, performance, readability

**Example Input:**
```python
def process_data(data):
    for item in data:
        for check in range(len(data)):
            if data[check] == item:
                result.append(item)
    return result
```

**Output:**
- O(n²) inefficiency
- Missing error handling
- Function does too much (SRP violation)

### Plugin 2: Docstring
**Reviews:** Documentation, comments, clarity, parameter docs

**Output:**
- Missing function docstring
- No parameter documentation
- No return type documentation

### Plugin 3: Security
**Reviews:** Vulnerabilities, injection risks, auth issues, data exposure

**Output:**
- No input validation
- File open without error handling
- Potential data exposure

## 🚀 Quick Start

### 1. Run Agent
```bash
cd code-review-agent
python src/code_review_agent.py
```

### 2. See Output
```
INTELLIGENT CODE REVIEW AGENT - MODEL ROUTING
==============================================

Mode: Live (Grok API)

REVIEWING CODE
===============

Review Type: CODE_QUALITY
Code: def process_data(data):...

Analysis:
- O(n²) inefficiency detected
- Error handling missing
- SRP violation - function too complex

ROUTING DECISION MATRIX
=======================
"Review design" → CODE_QUALITY plugin
"Add docs" → DOCSTRING plugin
"Security audit" → SECURITY plugin
```

## 🔧 Model Routing

**Smart Classification:**
```python
# Input code + feedback
code = "def process(data): ..."
feedback = "Check security"

# Router classifies automatically
→ SECURITY plugin (because "security" in feedback)

# Same plugins, different focus based on routing
```

## 📊 Architecture

```
CodeReviewAgent
├── ModelRouter
│   └── classify_review_type() → ReviewType
├── CodeQualityPlugin
│   └── review(code) → quality analysis
├── DocstringPlugin
│   └── review(code) → documentation analysis
└── SecurityScanPlugin
    └── review(code) → security issues
```

## 💡 Routing Examples

| Request | Type | Plugin | Focus |
|---------|------|--------|-------|
| "Review architecture" | CODE_QUALITY | Quality | Design patterns |
| "Add docstrings" | DOCSTRING | Docstring | Documentation |
| "Security audit" | SECURITY | Security | Vulnerabilities |
| "General review" | CODE_QUALITY | Quality | Default |

## 🔌 Model Routing Logic

```python
class ModelRouter:
    def classify_review_type(code, feedback):
        # Parse request
        if "security" in feedback or "vulnerab" in code:
            return ReviewType.SECURITY
        elif "doc" in feedback or "comment" in feedback:
            return ReviewType.DOCSTRING
        else:
            return ReviewType.CODE_QUALITY
```

## 📈 Benchmarking

Plugin performance metrics:

| Plugin | Latency | Memory | Quality |
|--------|---------|--------|---------|
| CodeQuality | ~3-4s | Medium | High |
| Docstring | ~2-3s | Low | High |
| Security | ~3-4s | Medium | High |

## 🎓 How It Works

### Step 1: Classification
```python
review_type = router.classify_review_type(code, feedback)
# Returns: CODE_QUALITY, DOCSTRING, or SECURITY
```

### Step 2: Plugin Execution
```python
if review_type == ReviewType.CODE_QUALITY:
    result = quality_plugin.review(code)
elif review_type == ReviewType.DOCSTRING:
    result = docstring_plugin.review(code)
else:
    result = security_plugin.review(code)
```

### Step 3: Report Generation
```python
return {
    "review_type": "code_quality",
    "analysis": "...",
    "timestamp": "2026-07-28T..."
}
```

## 🚀 Next Steps

### Quick Test
```bash
python src/code_review_agent.py
```

### Add Custom Code
Edit the `sample_code` variable in `main()`:
```python
sample_code = """
# Your code here
def my_function():
    pass
"""
```

### Extend Plugins
Add new analysis to any plugin:
```python
class MyPlugin:
    def review(self, code):
        # Add custom analysis
        pass
```

## 💰 Cost
- Per review: $0.01-0.05 (Grok API)
- Monthly (100 reviews): $1-5

## ✨ Key Benefits

✅ **Smart Routing** - Automatic classification
✅ **Fast** - Seconds per review
✅ **Specialized** - 3 focused plugins
✅ **Extensible** - Easy to add more plugins
✅ **Cost-effective** - $0.01 per review

---

**Status:** ✅ Ready to Run

**Start:** `python src/code_review_agent.py`

**Cost:** $0.01-0.05 per review
