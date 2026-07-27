# Available Models & Configuration Guide

## Recommended Models for Sales Intelligence Agent (Grok)

### 🏆 Top Recommendations

#### 1. **grok/compound** (RECOMMENDED) ⭐
- **Best for:** Production use, balanced performance
- **Capability:** Excellent for RAG grounding
- **RPM:** 30 | **RPD:** 250 | **TPM:** 70K
- **Use case:** Default choice for enterprise sales agents
- **Why:** Best balance of speed, quality, and cost

```env
LLM_MODEL=grok/compound
LLM_BASE_URL=https://api.x.ai/v1
```

#### 2. **llama-3.3-70b-versatile** (HIGHEST QUALITY)
- **Best for:** Complex reasoning, detailed analysis
- **Capability:** Highest quality responses (70B model)
- **RPM:** 30 | **RPD:** 1K | **TPM:** 12K | **Max Input:** 100K
- **Use case:** Deep deal analysis, complex objection handling
- **Why:** Most capable open model available

```env
LLM_MODEL=llama-3.3-70b-versatile
```

#### 3. **llama-3.1-8b-instant** (FASTEST & LIGHTWEIGHT)
- **Best for:** Quick responses, high throughput
- **Capability:** Good for simple queries
- **RPM:** 30 | **RPD:** 14.4K | **TPM:** 6K | **Max Input:** 500K
- **Use case:** Real-time dashboard queries, high volume
- **Why:** Fastest response time, lowest latency

```env
LLM_MODEL=llama-3.1-8b-instant
```

#### 4. **grok/compound-mini** (LIGHTWEIGHT)
- **Best for:** Cost optimization, simple queries
- **Capability:** Lightweight version of compound
- **RPM:** 30 | **RPD:** 250 | **TPM:** 70K
- **Use case:** Simple lookups, FAQs
- **Why:** Fastest and cheapest option

```env
LLM_MODEL=grok/compound-mini
```

#### 5. **openai/gpt-oss-120b** (PREMIUM)
- **Best for:** Maximum capability
- **Capability:** Highest reasoning power (120B model)
- **RPM:** 30 | **RPD:** 1K | **TPM:** 8K | **Max Input:** 200K
- **Use case:** Complex multi-turn conversations
- **Why:** Most powerful open-source model

```env
LLM_MODEL=openai/gpt-oss-120b
```

---

## Model Comparison

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| **llama-3.3-70b-versatile** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | **Production** |
| **openai/gpt-oss-120b** | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | Complex reasoning |
| **llama-3.1-8b-instant** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | Real-time |
| **grok/compound** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | General use |

---

## Setup Instructions

### 1. Get API Key
- **Together.ai:** [api.together.xyz](https://api.together.xyz)
- **Grok/X.ai:** [api.x.ai](https://api.x.ai)
- Or any OpenAI-compatible endpoint

### 2. Configure .env

```env
# For Together.ai (recommended)
LLM_API_KEY=your_together_api_key
LLM_MODEL=llama-3.3-70b-versatile
LLM_BASE_URL=https://api.together.xyz/v1

# OR for Grok
LLM_API_KEY=your_grok_api_key
LLM_MODEL=grok/compound
LLM_BASE_URL=https://api.x.ai/v1

# OR for any OpenAI-compatible endpoint
LLM_API_KEY=your_api_key
LLM_MODEL=your-model-name
LLM_BASE_URL=https://your-api-endpoint.com/v1
```

### 3. Run the Agent
```bash
python main.py
```

---

## Performance Metrics Explained

- **RPM:** Requests Per Minute (max concurrent requests)
- **RPD:** Requests Per Day (daily quota)
- **TPM:** Tokens Per Minute (throughput limit)
- **TPD:** Tokens Per Day (daily token limit)
- **ASH:** Active Sessions/Hour (concurrent users)
- **ASD:** Average Session Duration (how long sessions last)

---

## Choosing the Right Model

### For Production Sales Agent
```
Use: llama-3.3-70b-versatile
Reason: Best balance of speed, quality, and cost
Config: 
  - TPM: 12K (handles typical enterprise volume)
  - Max input: 100K (enough for deal context)
  - Quality: Excellent for RAG grounding
```

### For Real-time Dashboard
```
Use: llama-3.1-8b-instant
Reason: Fastest responses (critical for UI)
Config:
  - TPM: 6K (real-time constraint)
  - Speed: Instant responses
  - Good enough: For predefined queries
```

### For Deep Deal Analysis
```
Use: openai/gpt-oss-120b
Reason: Highest reasoning capability
Config:
  - TPM: 8K (slightly lower throughput)
  - Quality: Best responses
  - Use case: Complex objection handling
```

### For Simple Queries
```
Use: grok/compound or grok/compound-mini
Reason: Simple, cost-effective
Config:
  - TPM: 70K (very high throughput)
  - Good for: Basic lookups
  - Low complexity: FAQs, simple retrieval
```

---

## Testing Different Models

The agent automatically handles model switching. To test:

1. **Update .env with different model:**
   ```env
   LLM_MODEL=llama-3.3-70b-versatile
   ```

2. **Run the agent:**
   ```bash
   python main.py
   ```

3. **Monitor output:**
   - Response quality
   - Response time
   - Token usage
   - Grounding effectiveness

---

## Fallback Behavior

If API key not configured:
- Agent uses deterministic fallback responses
- Demonstrates functionality without API calls
- Perfect for testing/demo purposes

```env
# Leave empty to test fallback
LLM_API_KEY=
```

---

## Cost Estimation

### Together.ai Pricing (approximate)
- **llama-3.3-70b:** ~$0.65 per 1M input tokens
- **llama-3.1-8b:** ~$0.10 per 1M input tokens
- **gpt-oss-120b:** ~$1.20 per 1M input tokens

### Typical Usage per Query
- **Input:** 2-3K tokens (customer query + ChromaDB context)
- **Output:** 500 tokens (agent response)
- **Cost per query:** ~$0.002-$0.004

### Daily Estimate (100 queries/day)
- **Daily cost:** $0.20-$0.40
- **Monthly cost:** $6-$12
- **Annual cost:** $72-$144

---

## Recommendations by Use Case

### Enterprise Production (1000s of queries/day)
```
Model: llama-3.3-70b-versatile
Reason: Best ROI, excellent quality
Cost: ~$2-4/day
```

### Startup/SMB (100s of queries/day)
```
Model: llama-3.1-8b-instant
Reason: Cheapest, sufficient quality
Cost: ~$0.20-0.50/day
```

### Premium Service (need highest quality)
```
Model: openai/gpt-oss-120b
Reason: Best responses for complex deals
Cost: ~$4-8/day
```

### Demo/Testing (free)
```
Model: Any (with LLM_API_KEY empty)
Reason: Uses fallback responses
Cost: $0
```

---

## Troubleshooting

### "Model not found"
- Check model name spelling
- Verify API provider supports model
- Use recommended models above

### "Rate limit exceeded"
- Switch to faster model (llama-3.1-8b-instant)
- Increase wait time between requests
- Check TPM/RPD quotas

### "Timeout on LLM call"
- Switch to faster model
- Check network connectivity
- Reduce context size (fewer retrieved documents)

### "Poor response quality"
- Switch to higher capability model (openai/gpt-oss-120b)
- Improve prompt engineering
- Add more retrieved context

---

## Summary

| Scenario | Recommended Model | Reason |
|----------|-------------------|--------|
| **Production** | llama-3.3-70b-versatile | Best balance |
| **Real-time UI** | llama-3.1-8b-instant | Fastest |
| **Complex analysis** | openai/gpt-oss-120b | Most capable |
| **Cost-first** | grok/compound-mini | Cheapest |
| **Demo/Testing** | Any (with fallback) | Free |

---

**Default:** `llama-3.3-70b-versatile` - Start here!
