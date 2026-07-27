# Grok API Setup Guide

This guide explains how to get your Grok API key and configure it for the Legal Document Review Agent.

## 🔑 Getting Your Grok API Key

### Step 1: Create xAI Account
1. Go to [console.x.ai](https://console.x.ai)
2. Sign up or log in with your account
3. Navigate to the API section

### Step 2: Generate API Key
1. Click "Create API Key" or "New Key"
2. Give it a name: `legal-document-review`
3. Copy the generated key (looks like: `xai_...`)
4. **Save it securely** — you won't be able to see it again

### Step 3: Configure Your Project

#### Option A: Using Environment Variables (Recommended)
```bash
# Edit .env file in legal-document-review-agent directory
cp .env.example .env

# Add your API key
echo "XAI_API_KEY=xai_your_key_here" >> .env
```

#### Option B: Direct Configuration
```python
from src.legal_agent import GrokLegalReviewAgent
from src.rag_pipeline import initialize_rag_pipeline

pipeline = initialize_rag_pipeline()
agent = GrokLegalReviewAgent(
    pipeline,
    grok_api_key="xai_your_key_here",
    model="compound"  # or other models
)
```

## 📊 Available Grok Models

Choose the model that best fits your needs:

### Performance Models

| Model | ID | TPM | Use Case | Cost |
|-------|--|----|----------|------|
| **Grok Compound** | `compound` | 70K | Best legal reasoning, complex analysis | Higher |
| **Grok Compound Mini** | `compound-mini` | 70K | Fast, still good reasoning | Lower |
| **Llama 3.3 (70B)** | `llama-70b` | 12K | Balanced quality/speed | Medium |
| **Llama 3.1 (8B)** | `llama-8b` | 6K | High-volume, budget option | Lowest |

### Recommended for Legal Documents
```python
# Best quality (default)
agent = GrokLegalReviewAgent(pipeline, grok_api_key=key, model="compound")

# Balanced (recommended for most cases)
agent = GrokLegalReviewAgent(pipeline, grok_api_key=key, model="llama-70b")

# High volume / budget
agent = GrokLegalReviewAgent(pipeline, grok_api_key=key, model="llama-8b")
```

## 💰 Pricing & Rate Limits

### Tokens Per Minute (TPM) Limits
- Free Plan: Lower limits, 10 RPM
- Developer Plan: Higher TPM (see table above)

### Estimated Costs
- **Grok Compound:** ~$0.50-$1.00 per legal document
- **Llama 70B:** ~$0.10-$0.20 per document
- **Llama 8B:** ~$0.02-$0.05 per document

### Monthly Budget Examples
| Volume | Model | Monthly Cost |
|--------|-------|--------------|
| 100 docs | Compound | $50-100 |
| 100 docs | Llama 70B | $10-20 |
| 1000 docs | Llama 70B | $100-200 |

## 🚀 Running with Grok

### Full Pipeline with Grok
```bash
cd legal-document-review-agent
python src/main.py
```

**Output includes:**
- Grok-powered legal analysis
- Risk assessment with LLM reasoning
- Actionable recommendations
- ROI calculation with actual API costs

### Interactive Mode with Grok
```bash
python src/main.py interactive

Query: What are the liability clauses?
[Grok analyzes retrieved clauses and provides detailed legal analysis]
```

### Programmatic Usage
```python
from src.legal_agent import GrokLegalReviewAgent
from src.rag_pipeline import initialize_rag_pipeline
import os

pipeline = initialize_rag_pipeline()
api_key = os.getenv("XAI_API_KEY")

agent = GrokLegalReviewAgent(
    pipeline,
    grok_api_key=api_key,
    model="llama-70b"  # Balanced option
)

# Review a document
analysis = agent.generate_legal_analysis(
    query="Identify all liability and indemnification clauses",
    document_context={}
)

print(f"Risk Level: {analysis['legal_analysis']['risk_assessment']['risk_level']}")
print(f"Grok Analysis: {analysis['legal_analysis']['grok_analysis']}")
```

## 🔍 What Grok Does in This Agent

### Legal Analysis
- Parses retrieved clauses in legal context
- Identifies legal implications and risks
- Generates expert recommendations
- Understands legal terminology and conventions

### Example Analysis Output
```json
{
  "summary": "Document contains standard commercial terms with elevated liability exposure",
  "risk_level": "HIGH",
  "critical_issues": [
    "Unlimited liability cap",
    "Broad indemnification scope"
  ],
  "recommendations": [
    "Cap liability to 12-month fees paid",
    "Narrow indemnification to direct losses only",
    "Add carve-out for willful negligence"
  ],
  "grok_analysis": "[Detailed legal reasoning from Grok...]"
}
```

## ⚙️ Configuration Options

### .env File Example
```env
# Grok API Configuration
XAI_API_KEY=xai_your_api_key_here

# Choose model (optional, defaults to 'compound')
GROK_MODEL=llama-70b

# Data paths
DATA_DIR=./data/contracts
CHROMA_DB_PATH=./chroma_db

# Chunking parameters
CHUNK_SIZE=512
CHUNK_OVERLAP=0.2
```

### Advanced: Custom Model Selection
```python
from src.legal_agent import GROK_MODELS

# View available models
print(GROK_MODELS)

# Use specific model
agent = GrokLegalReviewAgent(
    pipeline,
    grok_api_key=api_key,
    model="llama-70b"
)
```

## 🚨 Troubleshooting

### "Unauthorized" Error
**Problem:** API key is invalid or expired
```
Error: HTTP 401 Unauthorized
```
**Solution:**
1. Verify API key in `.env`
2. Check key hasn't been revoked in console.x.ai
3. Ensure no extra spaces: `XAI_API_KEY=xai_xxx` (not `xai_xxx `)

### "Rate Limit Exceeded"
**Problem:** Too many requests too quickly
```
Error: HTTP 429 Too Many Requests
```
**Solution:**
1. Add delays between requests: `time.sleep(1)`
2. Use `llama-8b` model (higher TPM limits)
3. Upgrade to higher rate limits via x.ai console

### "No API Key Provided"
**Problem:** Agent running in demo mode
```
WARNING: No Grok API key provided. Using demo mode.
```
**Solution:**
1. Add `XAI_API_KEY` to `.env`
2. Or pass directly: `GrokLegalReviewAgent(..., grok_api_key="xai_...")`

### "Timeout"
**Problem:** API call taking too long
```
Error: Request timeout after 30 seconds
```
**Solution:**
1. Try a faster model: `llama-8b`
2. Reduce context size
3. Check internet connection

## 📈 Monitoring Usage

### View API Usage in Console
1. Go to [console.x.ai](https://console.x.ai)
2. Navigate to "Usage" or "Analytics"
3. Check tokens used, costs, rate limits

### Track in Your Application
```python
analysis = agent.generate_legal_analysis(query, {})

# Check which model was used
print(f"Model: {analysis['model_used']}")

# Estimate cost
estimated_cost = analysis.get('api_tokens', 0) * 0.000001  # Rough estimate
```

## 💡 Best Practices

### 1. Use Appropriate Model
- **High accuracy needed:** Use `compound`
- **Balanced approach:** Use `llama-70b`
- **High volume:** Use `llama-8b`

### 2. Optimize Costs
```python
# Good: Batch similar documents
queries = ["Get liability clauses", "Get termination terms"]
for query in queries:
    analysis = agent.generate_legal_analysis(query, {})

# Avoid: Unnecessary API calls
# Don't call Grok for every single chunk
```

### 3. Handle Errors Gracefully
```python
try:
    analysis = agent.generate_legal_analysis(query, {})
except Exception as e:
    logger.error(f"Grok API error: {e}")
    # Fallback to local analysis
    analysis = fallback_analysis(query)
```

### 4. Security
- Never commit `.env` file with API key
- Rotate API keys regularly
- Use separate keys for dev/prod
- Monitor usage for unusual patterns

## 📞 Support

### xAI Resources
- Documentation: [docs.x.ai](https://docs.x.ai)
- Status Page: [status.x.ai](https://status.x.ai)
- Community: [Discord](https://discord.gg/x-ai)

### This Project
- GitHub Issues: Report problems
- Logs: Check `legal_review_report.json`
- Debug: Enable logging in `src/main.py`

## 🎯 Next Steps

1. ✅ Get your API key from console.x.ai
2. ✅ Add it to `.env` file
3. ✅ Run `python src/main.py`
4. ✅ Watch Grok power your legal reviews!

---

**Ready to use Grok for legal document analysis!** 🚀
