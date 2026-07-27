# Setup & Usage Guide

## 🏗️ Installation

### 1. Clone/Navigate to Project
```bash
cd legal-document-review-agent
```

### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- **LlamaIndex** - Document orchestration
- **ChromaDB** - Vector database
- **HuggingFace** - Local embeddings (BAAI/bge-small-en-v1.5)
- **SentenceTransformers** - Cross-encoder re-ranking
- **rank-bm25** - Keyword search
- **Pydantic** - Configuration management

### 4. Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings (optional)
```

#### Minimal Setup (No API Keys Required)
The agent works out-of-the-box with free, local models:
- Embeddings: HuggingFace (downloaded automatically)
- Re-ranking: SentenceTransformer (downloaded automatically)

#### With Grok Integration (Optional)
For AI-powered legal reasoning:
1. Get API key from [console.x.ai](https://console.x.ai)
2. Add to `.env`: `XAI_API_KEY=xai_...`

## 🚀 Running the Agent

### Automated Pipeline
Runs all 5 steps end-to-end:
```bash
python src/main.py
```

**Output:**
- Downloads/prepares legal documents
- Builds vector index
- Performs sample queries
- Calculates ROI
- Saves report to `legal_review_report.json`

### Interactive Mode
Test specific queries:
```bash
python src/main.py interactive
```

**Usage:**
```
Query: What are the liability clauses?
Query: Identify indemnification obligations
Query: quit
```

## 📝 Sample Queries

### Risk Assessment
- "What are the liability and limitation of liability clauses?"
- "Identify all indemnification obligations"
- "What force majeure clauses exist?"

### Compliance & Legal
- "What confidentiality obligations are imposed?"
- "List all data protection requirements"
- "Identify termination and severance conditions"

### Business Terms
- "What payment terms and conditions exist?"
- "What are the service level commitments?"
- "Identify renewal and pricing terms"

## 📊 Understanding Output

### Analysis Results
```json
{
  "timestamp": "2024-01-15T10:30:45",
  "query": "What are liability clauses?",
  "rag_context": {
    "query": "...",
    "total_results": 5,
    "top_k_results": [...]
  },
  "legal_analysis": {
    "summary": "Document review identified...",
    "identified_clauses": [...],
    "risk_assessment": {
      "identified_risks": ["Unlimited liability", "Indemnity"],
      "risk_level": "HIGH",
      "critical_issues": [...]
    },
    "recommendations": [
      "Cap liability to 12-month fees",
      "Add carve-outs for willful negligence"
    ]
  }
}
```

### ROI Report
```
💰 Cost-Benefit Analysis:
   Manual Review: 2.0 hours/doc
   Agent Review: 0.33 hours/doc
   Time Saved: 1.67 hours/doc

   Annual Volume: 100 documents
   Total Hours Saved: 166.7 hours
   Gross Labor Savings: $25,005

   Annual API Costs: $50
   Infrastructure Costs: $6,000
   Total Annual Costs: $6,050

   NET ANNUAL SAVINGS: $18,955
   ROI: 313%
   Payback Period: 2.9 months
```

## 🔍 Troubleshooting

### Issue: "Module not found" errors
**Solution:** Ensure you're in the virtual environment:
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Issue: "No documents found"
**Solution:** Documents are auto-generated from sample templates. Check:
```bash
ls data/contracts/
# Should show employment_contract.txt, service_agreement.txt, etc.
```

### Issue: Slow first run (downloading models)
**Expected:** First run downloads ~500MB of models:
- `BAAI/bge-small-en-v1.5` (~400MB) - embeddings
- `cross-encoder/ms-marco-MiniLM-L-6-v2` (~100MB) - re-ranking

Subsequent runs will use cached models (fast).

### Issue: Out of memory
**Solution:** Reduce chunk size in `.env`:
```env
CHUNK_SIZE=256  # Default: 512
```

## 🔧 Customization

### Add Your Own Documents
Place PDFs or TXT files in `data/contracts/`:
```bash
cp your_contract.pdf data/contracts/
python src/main.py
```

### Adjust Chunking Strategy
Edit `src/rag_pipeline.py`:
```python
splitter = SentenceSplitter(
    chunk_size=256,        # Smaller chunks for detail
    chunk_overlap=50,      # Increase for context
)
```

### Customize Legal Terms
Edit `src/rag_pipeline.py` in `_extract_legal_terms()`:
```python
legal_terms = [
    "indemnity",
    "force majeure",
    "your_custom_term",  # Add here
]
```

### Adjust ROI Metrics
Edit `src/main.py` in `ReviewMetricsConfig`:
```python
metrics = ReviewMetricsConfig()
metrics.hourly_rate = 200      # Change lawyer rate
metrics.annual_document_volume = 500  # Change volume
```

## 📈 Performance Tuning

### For Speed:
```env
CHUNK_SIZE=512
CHUNK_OVERLAP=0.1  # Reduce from 0.2
```

### For Accuracy:
```env
CHUNK_SIZE=256
CHUNK_OVERLAP=0.5  # Increase overlap
```

### GPU Acceleration (if available)
Embeddings and re-ranking automatically use GPU if available.
To verify:
```python
import torch
print(torch.cuda.is_available())  # True if GPU detected
```

## 📊 Monitoring & Logging

### Enable Debug Logging
Edit `src/main.py`:
```python
logging.basicConfig(level=logging.DEBUG)
```

### Monitor Retrieval Quality
Check re-ranking scores in output:
```json
"top_k_results": [
  {
    "text": "...",
    "score": 0.87  # Higher is more relevant
  }
]
```

Scores > 0.7 indicate high confidence matches.

## 🚀 Production Deployment

### Generate Reports Programmatically
```python
from src.legal_agent import GrokLegalReviewAgent
from src.rag_pipeline import initialize_rag_pipeline

pipeline = initialize_rag_pipeline()
agent = GrokLegalReviewAgent(pipeline)

analysis = agent.generate_legal_analysis(
    query="What are liability clauses?",
    document_context={}
)
```

### Integrate with Web Service
```python
from fastapi import FastAPI
from src.legal_agent import GrokLegalReviewAgent

app = FastAPI()

@app.post("/review")
def review_document(query: str):
    agent = GrokLegalReviewAgent(...)
    return agent.generate_legal_analysis(query, {})
```

### Batch Processing
```python
queries = [
    "Identify liability clauses",
    "Extract termination conditions",
    "List indemnification obligations",
]

for query in queries:
    result = agent.generate_legal_analysis(query, {})
    save_result(result)
```

## 📚 Additional Resources

### LlamaIndex Documentation
https://docs.llamaindex.ai/

### ChromaDB Guides
https://docs.trychroma.com/

### HuggingFace Models
https://huggingface.co/BAAI/bge-small-en-v1.5

### Grok API Documentation
https://docs.x.ai/

## 🆘 Getting Help

1. **Check logs:** Review error messages in console output
2. **Check dependencies:** `pip list | grep -E "llama|chroma|sentence"`
3. **Test installation:** `python -c "from llama_index.core import Document; print('OK')"`
4. **Review README:** See main feature overview

## ✅ Verification Checklist

- [ ] Python 3.10+ installed
- [ ] Virtual environment activated
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] `.env` configured (if using Grok)
- [ ] Sample documents created: `ls data/contracts/`
- [ ] Test run successful: `python src/main.py`
- [ ] Report generated: `legal_review_report.json` exists

---

**Ready to review legal documents! 📋**
