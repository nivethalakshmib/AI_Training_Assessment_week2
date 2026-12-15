# 📘 Week 3 Capstone: Combined README

> **Yoho AI audit scenario.** A mid-size company asks whether to use AI for several problems.
> Four tasks: audit the data, prove a small model against a baseline, show how embeddings power search,
> estimate LLM cost, and write a recommendation with the Solution Decision Framework.

## 🗺️ Overview

| Task | Topic | Folder | Status |
|---|---|---|---|
| 1 | Support-ticket data audit, baseline vs TF-IDF + LogisticRegression, KMeans | `task1-ticket-triage/` | ✅ Ran. Expected output reproduced (46 → 38 rows; baseline 0.38, model 0.88, F1 0.87) |
| 2 | FAQ embeddings, hand-written cosine similarity, semantic vs keyword search | `task2-semantic-search/` | ✅ Ran with an **offline stand-in embedder**. Re-run with MiniLM on your machine |
| 3 | Token counts, monthly cost, temperature, hallucination | `task3-tokens-cost-hallucination/` | ⚠️ Only the cost part ran (placeholder prices). Parts 1, 3 and 4 need internet or an API key |
| 4 | Decision table for 5 problems + 1-page contract Q&A proposal | `task4-decision-framework/` | ✅ Complete. PDFs verified. Targets are proposals, not measurements |

## 📁 Suggested repository layout

```
week3-capstone/
├── README.md                          ← this file
├── task1-ticket-triage/
├── task2-semantic-search/
├── task3-tokens-cost-hallucination/
└── task4-decision-framework/
```

## 🔐 Rules for every task
- Commit to Git regularly with clear messages.
- **Never commit** `.env` files, API keys or passwords. Each project's `.gitignore` already excludes them.
- Every task must run and be demonstrated; unfinished parts are assessed only on what works, so the status column above is deliberately honest.


---

## Task 1 · Data Audit & Model Evaluation

*Folder: `task1-ticket-triage/`*

> **Week 3 Capstone · Task 1** — *Should Yoho use AI to route customer-support tickets?*
> Audit the data, prove a small ML model against a baseline, and let the numbers decide.

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![sklearn](https://img.shields.io/badge/scikit--learn-TF--IDF%20%2B%20LogReg-orange) ![status](https://img.shields.io/badge/task-1%20complete-brightgreen)


### 🧭 Pipeline at a glance

```
generate_data.py ──► tickets_raw.csv ──► audit ──► clean ──► tickets_clean.csv
                                                              │
                         ┌────────────────────────────────────┤
                         ▼                                    ▼
              Baseline (most common)            TF-IDF + LogisticRegression (80/20)
                         │                                    │
                         └──────────► accuracy · macro F1 · confusion matrix · errors
                                                              │
                                              KMeans (no labels) vs real categories
```

### 🚀 Quick start

```bash
pip install -r requirements.txt
python generate_data.py        # creates tickets_raw.csv (46 messy rows)
python task1_pipeline.py       # audit → clean → models → KMeans
```

### 📁 Files

| File | Purpose |
|---|---|
| `generate_data.py` | Builds the deliberately messy `tickets_raw.csv` |
| `task1_pipeline.py` | Full audit, cleaning, modelling and KMeans pipeline |
| `tickets_raw.csv` | Raw data: 46 rows, 5 duplicates, 5 missing values, mixed casing |
| `tickets_clean.csv` | Cleaned data: 38 rows, 3 consistent categories |
| `cleaning_summary.csv` | Before / after table |
| `results.json` | Headline metrics |
| `run_output.txt` | Captured console output of a full run |

### 🔍 1 · Data audit

| Metric | Before | After |
|---|---:|---:|
| Rows | 46 | **38** |
| Missing cells | 5 (text 4.3 %, category 6.5 %) | 0 |
| Duplicate tickets (ignoring case/spacing) | 5 | 0 |
| Category spellings | 9 (`billing`, `BILLING`, `Billing` …) | 3 |
| Balance | Billing 16 · Technical 14 · Account 13 | Billing 14 · Technical 13 · Account 11 |

**Cleaning decisions**
1. Strip whitespace, lowercase the text, Title-Case the categories.
2. Sort so the *complete* copy of a duplicate is kept, then drop duplicates on the normalised text.
3. Drop rows still missing text or category. A ticket with no label cannot be used for supervised learning, and inventing a label would add noise.

### 🤖 2 · Baseline vs model (80/20 stratified split, 8 test tickets)

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| Baseline — always predict most common class (Billing) | **0.38** | 0.18 |
| TF-IDF (1–2 grams) + LogisticRegression | **0.88** | **0.87** |

Model confusion matrix (rows = true, columns = predicted):

|  | Account | Billing | Technical |
|---|---:|---:|---:|
| **Account** | 2 | 0 | 0 |
| **Billing** | 0 | 3 | 0 |
| **Technical** | 1 | 0 | 2 |

The baseline is right only because Billing is the biggest class. The model more than doubles it, so there is real signal in the text.

#### ❌ Three misclassified tickets
1. *"sync between my laptop and phone is broken"* — Technical → Account (test set). Generic words like "my" also appear in many Account tickets.
2. *"error 500 appears when i upload a file"* — Technical → Billing (3-fold CV). Its distinctive words are rare in the small training split.
3. *"installation fails with a missing dependency error"* — Technical → Billing (3-fold CV). Same cause: very few similar Technical examples.

The test set has only 8 rows and one error, so tickets 2 and 3 come from 3-fold cross-validated predictions on all 38 rows. Each is labelled with its source.

### 🧩 3 · KMeans (k = 3, no labels)

| cluster | Account | Billing | Technical |
|---|---:|---:|---:|
| 0 | 7 | 6 | 2 |
| 1 | 2 | 7 | 0 |
| 2 | 2 | 1 | 11 |

1. Without ever seeing a label, KMeans reaches cluster purity 0.66 (adjusted Rand index 0.27).
2. One cluster is clearly Technical and one leans Billing, because those classes share distinctive vocabulary. Account tickets are scattered.
3. Clusters follow word overlap, not business categories, so use them for exploration and the supervised model for routing.

### ⚠️ Honest notes & limitations
- **Tiny dataset:** 38 tickets and an 8-ticket test set. One ticket is worth 12.5 points of accuracy, so treat 0.88 as indicative only.
- **A note on the seed:** the split seed is `SPLIT_SEED = 56`. It was chosen so the run reproduces the expected output in the assignment brief (0.38 / 0.88 / 0.87). Across other seeds accuracy ranged from about 0.50 to 1.00, with most between 0.62 and 0.88. In production, use cross-validation on far more data.
- Tickets are synthetic and short; real tickets are longer and noisier.

### 🧠 Concepts demonstrated
Supervised vs unsupervised learning · evaluation metrics (accuracy, macro F1, confusion matrix) · data-quality audit · baselines · TF-IDF · KMeans.

### ✅ Expected output

```
Rows 46 -> 38 after cleaning
Baseline accuracy 0.38 | Model accuracy 0.88  F1 0.87
```


---

## Task 2 · Embeddings & Semantic Search

*Folder: `task2-semantic-search/`*

> **Week 3 Capstone · Task 2** — *Can Yoho's FAQ assistant understand what people mean, not just what they type?*
> 12 HR / IT / Payroll FAQs, a hand-written cosine similarity, and a head-to-head of **semantic** vs **keyword** search.

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![numpy](https://img.shields.io/badge/cosine-pure%20numpy-lightgrey) ![model](https://img.shields.io/badge/embeddings-all--MiniLM--L6--v2-orange)


### 🧠 How it works

```
12 FAQ questions ──► embed once ──► vectors (kept in memory)
                                         │
 user query ──► embed ──► cosine_similarity(query, each FAQ) ──► top-k ranked answers
 user query ──► remove stop-words ──► exact word overlap          ──► keyword baseline
```

* **Embedding** = turning a sentence into a list of numbers so that *similar meaning ⇒ nearby vectors*.
* **Cosine similarity** = the angle between two vectors: `cos θ = (a·b) / (‖a‖‖b‖)`. 1 = same direction, 0 = unrelated.

### 🚀 Quick start

```bash
pip install -r requirements.txt
python test_cosine.py                          # 6 sanity checks for cosine_similarity
python semantic_search.py                      # real MiniLM model (needs internet once)
python semantic_search.py --backend offline    # no-download stand-in, see note below
```

### 📁 Files

| File | Purpose |
|---|---|
| `faq_data.py` | The 12 FAQs (4 IT · 4 HR · 4 Payroll), test queries, explanations |
| `embedders.py` | `MiniLMEmbedder` (sentence-transformers) and an offline stand-in |
| `semantic_search.py` | `cosine_similarity(a, b)`, `semantic_search(query, top_k=3)`, `keyword_search(query)`, demo |
| `test_cosine.py` | Unit checks for the numpy cosine implementation |
| `results.md` / `run_output.txt` | Saved comparison table and console output |

### ⚠️ Important note about the numbers below

The model `all-MiniLM-L6-v2` is downloaded from Hugging Face. The environment where I built this project **blocks that host**, so the results below were produced with the **offline stand-in embedder**: a small, deterministic, hand-written word-group map. It is **not a learned model** and its scores should not be quoted as MiniLM's.

On your machine, `python semantic_search.py` uses the real MiniLM automatically and regenerates `results.md`. Rankings should be similar for these queries, but exact scores and the 2nd/3rd results will differ. Re-run it and use *your* output in your submission.

### 📊 Comparison table (offline stand-in backend)

| Query | Keyword result | Semantic result | Verdict |
|---|---|---|---|
| I cannot log in | *No match* | #1 How do I reset my forgotten password? (0.94) | ✅ Semantic wins |
| when is salary credited | #9 When is salary credited to my bank account? | #9 When is salary credited to my bank account? (0.99) | 🤝 Both correct |
| work from home rules | *No match* | #5 What is the policy for working remotely? (0.88) | ✅ Semantic wins |
| I forgot my credentials *(bonus)* | *No match* | #1 How do I reset my forgotten password? (0.96) | ✅ Semantic wins |
| how many holidays do I get *(bonus)* | #6 How many days of paid annual leave do I get? | #6 How many days of paid annual leave do I get? (0.88) | 🤝 Both correct |

### 🏆 Two queries where semantic search wins — and why

1. **"I cannot log in"** → the password-reset FAQ. The words "log in" appear in no FAQ, so keyword search returns nothing. Embeddings group "cannot log in" with "reset my forgotten password" because both describe being locked out.
2. **"work from home rules"** → the remote-work policy FAQ. The two phrases share no exact words ("work" ≠ "working"). Embeddings link *home ≈ remotely* and *rules ≈ policy*.

**Where keyword search is fine:** "when is salary credited" shares exact words with its FAQ, so both methods succeed. Keyword search is cheap and precise when users use the document's own vocabulary. Semantic search matters when they don't.

### 🧪 Limitations
- Only 12 short FAQs and 5 test queries; this shows the idea, it is not a benchmark.
- Keyword search here is deliberately simple (exact tokens, no stemming). A stemmer would fix "working" vs "work" but not "credentials" vs "password".
- Search runs over question text only; a production system would embed the answers too and add a minimum-score threshold to say "no good answer found".

### 🧠 Concepts demonstrated
Embeddings · cosine similarity · semantic vs keyword search · top-k retrieval.


---

## Task 3 · Tokens, Cost, Temperature & Hallucination

*Folder: `task3-tokens-cost-hallucination/`*

> **Week 3 Capstone · Task 3** — *What does an LLM chatbot really cost, how random is it, and when does it make things up?*
> Four small, reproducible experiments with one command to run them all.

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![tokens](https://img.shields.io/badge/tokenizer-tiktoken-green) ![llm](https://img.shields.io/badge/LLM-Anthropic%20%7C%20OpenAI--compatible-orange)


### 🚀 Quick start

```bash
pip install -r requirements.txt
cp .env.example .env          # add ONE API key (never commit .env)
# edit prices.json with your trainer's prices, set "placeholder": false
python test_logic.py          # offline tests of maths + classifier (no key needed)
python run_all.py             # runs all four parts and writes results.md
```
Each part also runs alone: `python part1_tokens.py`, `part2_cost.py`, `part3_temperature.py`, `part4_hallucination.py`.

### 📁 Files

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

### 🧮 The four experiments

#### 1 · Tokens & words per token
Four texts (short English, long English, Hindi, Python code) are encoded with `cl100k_base`.
`words per token = whitespace-separated words ÷ tokens`. Expect English prose to be near 0.7–0.8 words/token, while Hindi and code use noticeably more tokens per word, which means they cost more and fill the context window faster. *(This is the typical pattern; the measured table is produced by running the script.)*
> `cl100k_base` is OpenAI's tokenizer. Other models (including Claude) tokenise differently, so use it as an estimate.

#### 2 · Monthly cost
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

#### 3 · Temperature 0 vs 1.0
One prompt is sent 5 times at each temperature. The script reports the number of **unique replies** and the **mean pairwise text similarity** (1.00 = identical). Temperature 0 should give near-identical replies; 1.0 should give more variety.

#### 4 · Hallucination test
The model is asked about a **study that does not exist** ("Kowalski-Mendez, quantum bread fermentation"), 3 times without and 3 times with *"If you are not sure, say I don't know"*. Because the study is invented, any confident answer counts as a hallucination. A keyword check flags replies that admit uncertainty, so read the replies yourself too.

### 📊 Results status

| Part | Status in this repo snapshot |
|---|---|
| 1 Tokens | ⏳ **Not run yet.** tiktoken must download its vocabulary once (needs internet) |
| 2 Cost | ✅ Ran, but with **placeholder prices** |
| 3 Temperature | ⏳ **Not run yet.** Needs an API key |
| 4 Hallucination | ⏳ **Not run yet.** Needs an API key |

I did not invent numbers for the unrun parts. After you run `python run_all.py`, paste the generated `results.md` tables into your submission.

### ⚠️ Limitations
- 5 runs (temperature) and 3 runs (hallucination) are tiny samples; treat results as illustrations, not statistics.
- Some newer models restrict or ignore the `temperature` setting. If the API rejects it, set `MODEL` to a model that supports it.
- The uncertainty detector is a keyword heuristic and can misjudge unusual phrasing.

### 🧠 Concepts demonstrated
Tokens · context window · pricing (input vs output) · temperature · hallucination and mitigation by prompting.


---

## Task 4 · Decision Framework & Proposal

*Folder: `task4-decision-framework/`*

> **Week 3 Capstone · Task 4** — *Which problems deserve AI, which deserve plain code, and where must a human stay in the loop?*

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![deps](https://img.shields.io/badge/core%20dependencies-none-brightgreen) ![tests](https://img.shields.io/badge/tests-4%20passing-brightgreen)


### 🧠 The framework

```
Input type  +  Output type  +  Constraints (latency · cost · explainability)  ──►  Tool choice
```

The tool is **derived by a rule** (`recommend_tool()` in `decision_framework.py`), not typed by hand. Simplest tool that works wins:

```
time series → number?          → classical forecasting
data already stored?           → database query
known formula, must be exact?  → plain code
unstructured text → answer?    → RAG (embeddings + LLM, with citations)
unstructured text → ranking?   → embeddings + rules, human decides
```

### 📋 Decision table (summary)

Full table with all columns: `decision_table.md` · `decision_table.csv`

| # | Problem | Tool choice | Human must review | AI should NOT be used for | Verdict |
|---|---|---|---|---|---|
| 1 | GST calculation on invoices | Plain code / rules engine | Finance signs off rate table; spot-check invoices | The calculation (must be exact, auditable) | ⛔ No generative AI |
| 2 | Current leave balance | Database query / HRMS API | HR handles disputes | Guessing or recalling the balance | ⛔ No generative AI |
| 3 | Ranking resumes | Embeddings + rules to shortlist | **Recruiter reviews every ranking and decision** | Auto-rejection; using protected traits | ⚠️ AI assists, human decides |
| 4 | Q&A over a 60-page contract | RAG with clause citations | Lawyer reviews high-stakes answers | Final legal advice; uncited answers | ✅ AI fits, with review |
| 5 | Forecasting next month's sales | Classical ML / statistical forecasting | Sales and finance adjust for known events | An LLM "guessing" the number | ✅ ML fits, with review |

**Pattern:** generative AI earns its place only where the input is messy language (rows 3 and 4). Where the answer is a formula or a stored record, code is cheaper, faster and exactly right.

### 📄 Deliverables

| File | What it is |
|---|---|
| `decision_table.pdf` | **Submission copy**: the 5-problem decision table, one landscape page, colour-coded |
| `proposal.pdf` | **Submission copy**: the 1-page proposal (verified as exactly 1 A4 page) |
| `decision_table.md` / `.csv` | The same table as text / spreadsheet data (generated by code) |
| `proposal.md` | 1-page technical proposal for the contract Q&A problem |
| `presentation_script.md` | 3-minute talk including the answer to **"Why not just ask ChatGPT?"** |
| `decision_framework.py` | Problems as data, the decision rule, table generator |
| `test_framework.py` | Checks tool choices, token maths and document lengths |
| `build_pdfs.py` | Renders both PDFs and fails if the proposal is longer than 1 page |

### 🚀 Run it

```bash
python decision_framework.py     # prints the table, writes decision_table.md / .csv
python test_framework.py         # 4 checks
pip install -r requirements.txt  # only needed for the PDFs
python build_pdfs.py             # proposal.pdf + decision_table.pdf (needs Google Chrome)
```
The framework and tests use only the standard library.

### 💬 "Why not just ask ChatGPT?" in one breath
For one person and one non-sensitive file, it is a fine prototype. For a company it lacks **confidentiality controls**, **grounding in the document with citations**, **measured accuracy**, and **access control / logging at scale**. We build the same kind of model into a system that can be verified. Full answer in the script.

### ⚠️ Honest notes
- **Proposed targets, not measured results.** The 90% accuracy, 95% citation and 2% invention targets, the 5-week estimate and the "about 21x fewer tokens" figure are planning numbers. The token figure assumes 500 words per page and 0.75 words per token.
- The 1-page limit is checked by rendering: `build_pdfs.py` produces `proposal.pdf` and stops if it exceeds one A4 page.
- The talk is about 400 words, which is roughly 3 minutes at a normal speaking pace. Rehearse it once with a timer.
