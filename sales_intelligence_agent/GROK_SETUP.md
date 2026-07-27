# Grok Setup Guide for Sales Intelligence Agent

## Quick Start

### 1. Add Your Grok API Key to .env

Edit `.env` and update:
```env
LLM_API_KEY=your_grok_api_key_here
LLM_MODEL=grok/compound
LLM_BASE_URL=https://api.x.ai/v1
```

### 2. Choose Your Model

**Recommended for Sales Agent:** `grok/compound`

```env
LLM_MODEL=grok/compound
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Agent

```bash
python main.py
```

---

## Available Grok Models

### Production / Balanced (RECOMMENDED)
```
grok/compound
- General purpose, good balance
- Best for enterprise sales agents
```

### Lightweight / Fast
```
grok/compound-mini
- Lighter version of compound
- Fastest response time
- Best for high volume / real-time
```

### High Quality
```
llama-3.3-70b-versatile
- 70B parameter model
- Highest quality responses
- Best for complex analysis
```

### Premium / Maximum Capability
```
openai/gpt-oss-120b
- 120B parameter model
- Most powerful reasoning
- Best for complex conversations
```

### Fast & Lightweight
```
llama-3.1-8b-instant
- 8B parameter model
- Fastest inference
- Best for simple queries
```

---

## Configuration Examples

### Production Setup
```env
LLM_API_KEY=your_grok_api_key
LLM_MODEL=grok/compound
LLM_BASE_URL=https://api.x.ai/v1
```

### High Performance Setup
```env
LLM_API_KEY=your_grok_api_key
LLM_MODEL=llama-3.3-70b-versatile
LLM_BASE_URL=https://api.x.ai/v1
```

### Cost-Optimized Setup
```env
LLM_API_KEY=your_grok_api_key
LLM_MODEL=grok/compound-mini
LLM_BASE_URL=https://api.x.ai/v1
```

### Real-time Dashboard Setup
```env
LLM_API_KEY=your_grok_api_key
LLM_MODEL=llama-3.1-8b-instant
LLM_BASE_URL=https://api.x.ai/v1
```

---

## Testing the Setup

### 1. Quick Test
```bash
python main.py
```

Expected output:
```
======================================================================
🏢 SALES INTELLIGENCE AGENT - SETUP
======================================================================

[1/6] Initializing ChromaDB vector store...
✅ ChromaDB initialized: sales-memory at ./chromadb_data

[2/6] Loading embeddings model...
Loading embeddings model: sentence-transformers/all-MiniLM-L6-v2
✅ Embeddings model loaded

[3/6] Loading CRM data from CSV...
✅ Loaded 10 CRM records from CSV
...
```

### 2. Verify LLM Connection
Look for:
```
✅ LLM API configured with model: grok/compound
```

### 3. Test Grounding
The agent will ask questions and show:
```
📚 RETRIEVED DOCUMENTS: 3
[1] Contoso ERP Migration
    Relevance: 95.2%
...

✅ GROUNDING VERIFICATION:
   Grounded: True
   Confidence: 100.0%
```

---

## Troubleshooting

### "LLM API error: HTTP 401"
**Issue:** Invalid or missing API key
**Fix:** Check `LLM_API_KEY` in .env is correct

### "LLM API error: HTTP 404"
**Issue:** Wrong model name or base URL
**Fix:** 
- Verify model name from available list
- Check `LLM_BASE_URL=https://api.x.ai/v1`

### "Timeout on LLM call"
**Issue:** Model is slow or API is down
**Fix:**
- Try faster model: `grok/compound-mini` or `llama-3.1-8b-instant`
- Check network connection
- Wait and retry

### "Model not found"
**Issue:** Model name incorrect or unavailable
**Fix:**
- Use one of recommended models above
- Check spelling: `grok/compound` (not `grok-compound`)

### "Response quality is poor"
**Issue:** Model too lightweight
**Fix:**
- Switch to higher capacity: `llama-3.3-70b-versatile`

### "Fallback responses appearing"
**Issue:** API key not configured
**Fix:**
- Add `LLM_API_KEY` to .env
- Restart Python script

---

## Performance Benchmarks

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| grok/compound | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | Production* |
| grok/compound-mini | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Cost/Speed |
| llama-3.3-70b | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | Quality |
| llama-3.1-8b | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | Real-time |
| openai/gpt-oss-120b | ⭐ | ⭐⭐⭐⭐⭐ | ⭐ | Premium |

*Recommended default

---

## Feature Demonstrations

The agent demonstrates:

1. **ChromaDB Semantic Search**
   - Retrieves 10 D365 opportunity records
   - Semantic similarity matching

2. **Short-term Memory**
   - Maintains last 5 conversation turns
   - Context-aware responses

3. **Long-term Memory**
   - Stores deal summaries in ChromaDB
   - Persistent across sessions

4. **RAG Grounding**
   - Retrieves relevant CRM context
   - Grounds LLM responses in actual data
   - Prevents hallucinations

5. **Row-level Access Control**
   - Filters by salesperson_id
   - Data isolation per salesperson

6. **Grounded vs Ungrounded**
   - Shows impact of RAG
   - Grounded: fact-based, accurate
   - Ungrounded: may fabricate

---

## Sample Queries to Try

### Sales Intelligence
```
"What were the blockers for the Contoso deal?"
"Tell me about the Adventure Works opportunity"
"What's the status of the Fabrikam opportunity?"
```

### Row-level Access
```
# As SP001 (Alice Johnson)
"What are my open deals and their blockers?"

# As SP002 (Bob Smith)
"Show me my current pipeline"

# As SP003 (Carol Martinez)
"List all my opportunities and next steps"
```

### Analysis
```
"Which of my deals have budget concerns?"
"What are the common blockers across my deals?"
"Which opportunities are closest to closing?"
```

---

## API Costs

**Grok Pricing (approximate):**
- Most models: ~$1-2 per 1M tokens
- Typical query: 2-3K input + 500 output tokens
- Cost per query: ~$0.003-0.005
- Monthly (100 queries/day): ~$10-15

**Ultra-cheap option:**
- Use `grok/compound-mini`
- Cost: ~50% less
- Monthly (100 queries/day): ~$5-8

---

## Next Steps

1. ✅ Add `LLM_API_KEY` to .env
2. ✅ Choose model (default: `grok/compound`)
3. ✅ Run `python main.py`
4. ✅ See agent in action
5. ✅ Try different queries
6. ✅ Compare grounded vs ungrounded responses

**Happy building! 🚀**
