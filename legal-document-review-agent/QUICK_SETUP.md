# Quick Setup - 3 Minutes to Legal AI Review

## Step 1: Add Your Groq API Key

Edit `.env` file:
```env
XAI_API_KEY=gsk_your_groq_api_key_here
```

**Don't have an API key?**
1. Visit [console.groq.com](https://console.groq.com)
2. Sign up or login
3. Create API key
4. Copy to `.env`

## Step 2: Test with Quick Start

```bash
python quick_start.py
```

**Expected output:**
```
======================================================================
LEGAL DOCUMENT REVIEW AGENT - QUICK START
======================================================================

[OK] Groq API connected

======================================================================
ANALYZING LEGAL DOCUMENT WITH GROQ
======================================================================

[Query 1] What are the key liability clauses?
----------------------------------------------------------------------

According to the employment agreement provided, the key liability 
clauses are found in Section 3 (LIABILITY AND INDEMNIFICATION):

1. Limitation of Liability (3.1): The employer's liability is capped 
   at the annual salary amount...
```

## Step 3: Choose Your Path

### Path A: Quick Groq-Only Reviews (No RAG)
```bash
# Run quick_start.py anytime
python quick_start.py

# Use for:
# - Quick legal summaries
# - Risk assessments
# - Clause analysis
# - Cost-effective reviews
```

### Path B: Full RAG Pipeline (Recommended)
```bash
# Install full stack (may take 5-10 minutes)
pip install -r requirements.txt

# Run full pipeline with vector search + Groq
python src/main.py

# Or interactive mode
python src/main.py interactive
```

## Understanding the Difference

### Quick Start (Groq Only)
- **Speed:** Instant (single API call)
- **Features:** Risk assessment, clause analysis
- **Cost:** Lowest (~$0.01 per query)
- **Accuracy:** Good (relies on Groq's training)

### Full RAG Pipeline
- **Speed:** Slightly slower (retrieval + analysis)
- **Features:** Document search + clause extraction + analysis
- **Cost:** Low (~$0.10-0.50 per document)
- **Accuracy:** Highest (context-aware + Groq reasoning)

## Groq Models Available

Use any model by editing `quick_start.py`:

```python
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",  # Change this
    ...
)
```

| Model | Speed | Quality | Cost |
|-------|-------|---------|------|
| llama-3.1-8b-instant | ⚡⚡⚡ | Good | Lowest |
| llama-3.3-70b-versatile | ⚡⚡ | Excellent | Low |
| mixtral-8x7b-32768 | ⚡ | Excellent | Medium |

## Common Tasks

### Review a Sample Agreement
```bash
python quick_start.py
```

### Analyze Custom Document
Edit `quick_start.py` - replace `sample_doc` with your text:

```python
sample_doc = """
[Paste your legal document here]
"""
```

Then run:
```bash
python quick_start.py
```

### Interactive Legal Q&A
```bash
python -c "
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()
client = Groq(api_key=os.getenv('XAI_API_KEY'))

while True:
    query = input('Legal Question: ')
    if query.lower() == 'quit':
        break
    
    response = client.chat.completions.create(
        model='llama-3.3-70b-versatile',
        messages=[{'role': 'user', 'content': query}],
        max_tokens=500,
    )
    print(f\"Answer: {response.choices[0].message.content}\n\")
"
```

### Batch Review Multiple Clauses
Edit `quick_start.py` and add more queries:

```python
queries = [
    "Analyze liability clauses",
    "Review confidentiality terms",
    "Check termination conditions",
    "Identify indemnification language",
]
```

## Troubleshooting

### "XAI_API_KEY not found"
```bash
# Check .env exists
ls .env

# Create it if missing
cp .env.example .env

# Add your key
echo "XAI_API_KEY=gsk_your_key" >> .env
```

### "API Error: 401 Unauthorized"
```
Error: 401 Unauthorized - Check your API key
```
1. Visit [console.groq.com](https://console.groq.com)
2. Verify API key is active (not revoked)
3. Copy the exact key to `.env`
4. No leading/trailing spaces!

### "Rate Limit Exceeded"
```
Error: 429 Too Many Requests
```
Solution:
- Use `llama-3.1-8b-instant` (higher rate limit)
- Add `time.sleep(1)` between requests
- Check rate limits at console.groq.com

### "Module not found: Groq"
```bash
# Reinstall
pip install groq python-dotenv requests rank-bm25
```

## Next Steps

1. ✅ Add API key to `.env`
2. ✅ Run `python quick_start.py`
3. ⏭️ Try interactive mode above
4. ⏭️ Install full RAG: `pip install -r requirements.txt`
5. ⏭️ Run `python src/main.py`

## Cost Estimation

| Task | Model | Cost |
|------|-------|------|
| Clause analysis | llama-8b | $0.01-0.05 |
| Contract review | llama-70b | $0.10-0.20 |
| Batch 100 docs | llama-70b | $10-20 |

**vs Enterprise Legal AI:**
- LawGeex: $25/doc ($2,500/month for 100)
- LegalSifter: $20/doc ($2,000/month)
- **Groq:** $0.10/doc ($10/month) ← 200x cheaper!

## Support

- **Groq Docs:** [docs.groq.com](https://docs.groq.com)
- **API Status:** [status.groq.com](https://status.groq.com)
- **Issues?** Run with debug:
  ```bash
  python -c "import logging; logging.basicConfig(level=logging.DEBUG)"
  ```

---

**Ready? Run:** `python quick_start.py` 🚀
