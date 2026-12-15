# 🔎 FAQ Semantic Search — Embeddings vs Keywords

> **Week 3 Capstone · Task 2** — *Can Yoho's FAQ assistant understand what people mean, not just what they type?*
> 12 HR / IT / Payroll FAQs, a hand-written cosine similarity, and a head-to-head of **semantic** vs **keyword** search.

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![numpy](https://img.shields.io/badge/cosine-pure%20numpy-lightgrey) ![model](https://img.shields.io/badge/embeddings-all--MiniLM--L6--v2-orange)

---

## 🧠 How it works

```
12 FAQ questions ──► embed once ──► vectors (kept in memory)
                                         │
 user query ──► embed ──► cosine_similarity(query, each FAQ) ──► top-k ranked answers
 user query ──► remove stop-words ──► exact word overlap          ──► keyword baseline
```

* **Embedding** = turning a sentence into a list of numbers so that *similar meaning ⇒ nearby vectors*.
* **Cosine similarity** = the angle between two vectors: `cos θ = (a·b) / (‖a‖‖b‖)`. 1 = same direction, 0 = unrelated.

## 🚀 Quick start

```bash
pip install -r requirements.txt
python test_cosine.py                          # 6 sanity checks for cosine_similarity
python semantic_search.py                      # real MiniLM model (needs internet once)
python semantic_search.py --backend offline    # no-download stand-in, see note below
```

## 📁 Files

| File | Purpose |
|---|---|
| `faq_data.py` | The 12 FAQs (4 IT · 4 HR · 4 Payroll), test queries, explanations |
| `embedders.py` | `MiniLMEmbedder` (sentence-transformers) and an offline stand-in |
| `semantic_search.py` | `cosine_similarity(a, b)`, `semantic_search(query, top_k=3)`, `keyword_search(query)`, demo |
| `test_cosine.py` | Unit checks for the numpy cosine implementation |
| `results.md` / `run_output.txt` | Saved comparison table and console output |

## ⚠️ Important note about the numbers below

The model `all-MiniLM-L6-v2` is downloaded from Hugging Face. The environment where I built this project **blocks that host**, so the results below were produced with the **offline stand-in embedder**: a small, deterministic, hand-written word-group map. It is **not a learned model** and its scores should not be quoted as MiniLM's.

On your machine, `python semantic_search.py` uses the real MiniLM automatically and regenerates `results.md`. Rankings should be similar for these queries, but exact scores and the 2nd/3rd results will differ. Re-run it and use *your* output in your submission.

## 📊 Comparison table (offline stand-in backend)

| Query | Keyword result | Semantic result | Verdict |
|---|---|---|---|
| I cannot log in | *No match* | #1 How do I reset my forgotten password? (0.94) | ✅ Semantic wins |
| when is salary credited | #9 When is salary credited to my bank account? | #9 When is salary credited to my bank account? (0.99) | 🤝 Both correct |
| work from home rules | *No match* | #5 What is the policy for working remotely? (0.88) | ✅ Semantic wins |
| I forgot my credentials *(bonus)* | *No match* | #1 How do I reset my forgotten password? (0.96) | ✅ Semantic wins |
| how many holidays do I get *(bonus)* | #6 How many days of paid annual leave do I get? | #6 How many days of paid annual leave do I get? (0.88) | 🤝 Both correct |

## 🏆 Two queries where semantic search wins — and why

1. **"I cannot log in"** → the password-reset FAQ. The words "log in" appear in no FAQ, so keyword search returns nothing. Embeddings group "cannot log in" with "reset my forgotten password" because both describe being locked out.
2. **"work from home rules"** → the remote-work policy FAQ. The two phrases share no exact words ("work" ≠ "working"). Embeddings link *home ≈ remotely* and *rules ≈ policy*.

**Where keyword search is fine:** "when is salary credited" shares exact words with its FAQ, so both methods succeed. Keyword search is cheap and precise when users use the document's own vocabulary. Semantic search matters when they don't.

## 🧪 Limitations
- Only 12 short FAQs and 5 test queries; this shows the idea, it is not a benchmark.
- Keyword search here is deliberately simple (exact tokens, no stemming). A stemmer would fix "working" vs "work" but not "credentials" vs "password".
- Search runs over question text only; a production system would embed the answers too and add a minimum-score threshold to say "no good answer found".

## 🧠 Concepts demonstrated
Embeddings · cosine similarity · semantic vs keyword search · top-k retrieval.
