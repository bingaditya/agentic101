# Installation Guide - Legal Document Review Agent

## System Requirements

- **Python:** 3.8.1 - 3.11.x (Groq SDK compatibility)
  - Note: Python 3.13.7 detected - using compatible package versions
- **RAM:** 2GB minimum (4GB+ recommended)
- **Disk Space:** ~2GB for models (auto-downloaded on first run)

## Step-by-Step Installation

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

**What gets installed:**
- `llama-index` - Document orchestration
- `chromadb` - Vector database
- `sentence-transformers` - Re-ranking models
- `groq` - Groq SDK for API calls
- `huggingface` - Embeddings
- `rank-bm25` - Keyword search
- Plus supporting libraries

### 4. Setup API Key
```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:
```env
XAI_API_KEY=gsk_your_groq_api_key_here
```

### 5. Test Installation
```bash
python test_grok_integration.py
```

Expected output:
```
✓ API Key found
✓ RAG Pipeline ready
✓ Calling Groq API...
✓ SUCCESS! Groq API is working!
```

### 6. Run Full Pipeline
```bash
python src/main.py
```

## Troubleshooting

### "Module not found" Error
```
ModuleNotFoundError: No module named 'groq'
```
**Solution:**
```bash
# Ensure venv is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Reinstall dependencies
pip install -r requirements.txt
```

### "No API Key" Warning
```
WARNING: No Groq API key provided. Using demo mode.
```
**Solution:**
1. Edit `.env` file
2. Add: `XAI_API_KEY=gsk_your_key`
3. Restart Python process

### ImportError: "cannot import name 'Groq'"
```
ImportError: cannot import name 'Groq' from 'groq'
```
**Solution:**
```bash
pip install --upgrade groq
```

### "Timeout" or Slow First Run
**Normal!** First run downloads embeddings (~500MB):
- BAAI/bge-small-en-v1.5 (~400MB)
- cross-encoder/ms-marco-MiniLM-L-6-v2 (~100MB)

Cached on subsequent runs (10x faster).

### Out of Memory Error
**Solution:**
Reduce chunk size in `.env`:
```env
CHUNK_SIZE=256  # Default: 512
```

## Dependency Versions

| Package | Version | Purpose |
|---------|---------|---------|
| llama-index | 0.10.48 | Orchestration |
| chromadb | 0.4.24 | Vector DB |
| sentence-transformers | 2.2.2 | Re-ranking |
| groq | >=0.4.1 | API client |
| pydantic | 2.5.0 | Config |
| python-dotenv | 1.0.0 | .env support |
| rank-bm25 | 0.2.2 | Keyword search |
| pypdf | 4.0.1 | PDF reading |

## Verify Installation

Run this to confirm everything works:

```bash
python -c "
from groq import Groq
from llama_index.core import Document
from chromadb import PersistentClient
from sentence_transformers import CrossEncoder
print('✓ All imports successful!')
"
```

## Next Steps

1. ✅ Virtual environment created
2. ✅ Dependencies installed
3. ⏭️ Add Groq API key to `.env`
4. ⏭️ Run `python test_grok_integration.py`
5. ⏭️ Run `python src/main.py`

## Getting Help

**Installation Issues:**
- Check Python version: `python --version`
- Check pip version: `pip --version`
- Try upgrading pip: `pip install --upgrade pip`

**Groq API Issues:**
- Check API key format (should start with `gsk_`)
- Visit [console.groq.com](https://console.groq.com) to verify key

**Package Issues:**
- Clear pip cache: `pip cache purge`
- Reinstall: `pip install --force-reinstall -r requirements.txt`

---

**Installation complete! Ready to review legal documents.** 🚀
