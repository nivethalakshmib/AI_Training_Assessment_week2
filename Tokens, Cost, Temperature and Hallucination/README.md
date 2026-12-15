# 🪙 Tokens, Cost, Temperature & Hallucination

> **Week 3 Capstone · Task 3** — *What does an LLM chatbot really cost, how random is it, and when does it make things up?*
> Four small, reproducible experiments with one command to run them all.

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![tokens](https://img.shields.io/badge/tokenizer-tiktoken-green) ![llm](https://img.shields.io/badge/LLM-Anthropic%20%7C%20OpenAI--compatible-orange)

---

## 🚀 Quick start

```bash
pip install -r requirements.txt
cp .env.example .env          # add ONE API key (never commit .env)
# edit prices.json with your trainer's prices, set "placeholder": false
python test_logic.py          # offline tests of maths + classifier (no key needed)
python run_all.py             # runs all four parts and writes results.md
```
Each part also runs alone: `python part1_tokens.py`, `part2_cost.py`, `part3_temperature.py`, `part4_hallucination.py`.

## 📁 Files

| File | Purpose |
|---|---|
| `config.py` | The 4 texts, workload numbers, prompts, run counts |
| `prices.json` | Per-million-token prices (**edit with your trainer's numbers**) |
| `llm_client.py` | One `generate()` function for Anthropic or OpenAI-compatible APIs |
| `part1_tokens.py` | Token counts + words per token (tiktoken) |
| `part2_cost.py` | Monthly cost calculator |
| `part3_temperature.py` | 5 runs at temperature 0 and 1.0, variation metrics |
| `part4_hallucination.py` | Invented-fact question with / without "say I don't know" |
| `run_all.py` | Runs everything → `results.md` |
| `test_logic.py` | Offline tests using fake encoders / fake replies |

## 🧮 The four experiments

### 1 · Tokens & words per token
Four texts (short English, long English, Hindi, Python code) are encoded with `cl100k_base`.
`words per token = whitespace-separated words ÷ tokens`. Expect English prose to be near 0.7–0.8 words/token, while Hindi and code use noticeably more tokens per word, which means they cost more and fill the context window faster. *(This is the typical pattern; the measured table is produced by running the script.)*
> `cl100k_base` is OpenAI's tokenizer. Other models (including Claude) tokenise differently, so use it as an estimate.

### 2 · Monthly cost
```
chats/month  = 300 chats/day × 30 days            = 9,000
input tokens = 9,000 × 1,200                       = 10,800,000
output tokens= 9,000 × 300                         =  2,700,000
cost = input_tokens/1e6 × input_price + output_tokens/1e6 × output_price
```
Output tokens are a quarter of the volume but usually cost several times more per token, so they often dominate the bill.

| Model | Input $/1M | Output $/1M | Monthly total |
|---|---:|---:|---:|
| Small model (**PLACEHOLDER**) | 0.50 | 1.50 | 9.45 |
| Large model (**PLACEHOLDER**) | 3.00 | 15.00 | 72.90 |

> ⚠️ These prices are **placeholders I made up to show the arithmetic**. They are not real prices and not your trainer's. Edit `prices.json` and re-run.

### 3 · Temperature 0 vs 1.0
One prompt is sent 5 times at each temperature. The script reports the number of **unique replies** and the **mean pairwise text similarity** (1.00 = identical). Temperature 0 should give near-identical replies; 1.0 should give more variety.

### 4 · Hallucination test
The model is asked about a **study that does not exist** ("Kowalski-Mendez, quantum bread fermentation"), 3 times without and 3 times with *"If you are not sure, say I don't know"*. Because the study is invented, any confident answer counts as a hallucination. A keyword check flags replies that admit uncertainty, so read the replies yourself too.

## 📊 Results status

| Part | Status in this repo snapshot |
|---|---|
| 1 Tokens | ⏳ **Not run yet.** tiktoken must download its vocabulary once (needs internet) |
| 2 Cost | ✅ Ran, but with **placeholder prices** |
| 3 Temperature | ⏳ **Not run yet.** Needs an API key |
| 4 Hallucination | ⏳ **Not run yet.** Needs an API key |

I did not invent numbers for the unrun parts. After you run `python run_all.py`, paste the generated `results.md` tables into your submission.

## ⚠️ Limitations
- 5 runs (temperature) and 3 runs (hallucination) are tiny samples; treat results as illustrations, not statistics.
- Some newer models restrict or ignore the `temperature` setting. If the API rejects it, set `MODEL` to a model that supports it.
- The uncertainty detector is a keyword heuristic and can misjudge unusual phrasing.

## 🧠 Concepts demonstrated
Tokens · context window · pricing (input vs output) · temperature · hallucination and mitigation by prompting.
