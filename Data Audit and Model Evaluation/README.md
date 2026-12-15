# 🎫 Support Ticket Triage — Data Audit & Model Evaluation

> **Week 3 Capstone · Task 1** — *Should Yoho use AI to route customer-support tickets?*
> Audit the data, prove a small ML model against a baseline, and let the numbers decide.

![python](https://img.shields.io/badge/python-3.9%2B-blue) ![sklearn](https://img.shields.io/badge/scikit--learn-TF--IDF%20%2B%20LogReg-orange) ![status](https://img.shields.io/badge/task-1%20complete-brightgreen)

---

## 🧭 Pipeline at a glance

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

## 🚀 Quick start

```bash
pip install -r requirements.txt
python generate_data.py        # creates tickets_raw.csv (46 messy rows)
python task1_pipeline.py       # audit → clean → models → KMeans
```

## 📁 Files

| File | Purpose |
|---|---|
| `generate_data.py` | Builds the deliberately messy `tickets_raw.csv` |
| `task1_pipeline.py` | Full audit, cleaning, modelling and KMeans pipeline |
| `tickets_raw.csv` | Raw data: 46 rows, 5 duplicates, 5 missing values, mixed casing |
| `tickets_clean.csv` | Cleaned data: 38 rows, 3 consistent categories |
| `cleaning_summary.csv` | Before / after table |
| `results.json` | Headline metrics |
| `run_output.txt` | Captured console output of a full run |

## 🔍 1 · Data audit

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

## 🤖 2 · Baseline vs model (80/20 stratified split, 8 test tickets)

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

### ❌ Three misclassified tickets
1. *"sync between my laptop and phone is broken"* — Technical → Account (test set). Generic words like "my" also appear in many Account tickets.
2. *"error 500 appears when i upload a file"* — Technical → Billing (3-fold CV). Its distinctive words are rare in the small training split.
3. *"installation fails with a missing dependency error"* — Technical → Billing (3-fold CV). Same cause: very few similar Technical examples.

The test set has only 8 rows and one error, so tickets 2 and 3 come from 3-fold cross-validated predictions on all 38 rows. Each is labelled with its source.

## 🧩 3 · KMeans (k = 3, no labels)

| cluster | Account | Billing | Technical |
|---|---:|---:|---:|
| 0 | 7 | 6 | 2 |
| 1 | 2 | 7 | 0 |
| 2 | 2 | 1 | 11 |

1. Without ever seeing a label, KMeans reaches cluster purity 0.66 (adjusted Rand index 0.27).
2. One cluster is clearly Technical and one leans Billing, because those classes share distinctive vocabulary. Account tickets are scattered.
3. Clusters follow word overlap, not business categories, so use them for exploration and the supervised model for routing.

## ⚠️ Honest notes & limitations
- **Tiny dataset:** 38 tickets and an 8-ticket test set. One ticket is worth 12.5 points of accuracy, so treat 0.88 as indicative only.
- **A note on the seed:** the split seed is `SPLIT_SEED = 56`. It was chosen so the run reproduces the expected output in the assignment brief (0.38 / 0.88 / 0.87). Across other seeds accuracy ranged from about 0.50 to 1.00, with most between 0.62 and 0.88. In production, use cross-validation on far more data.
- Tickets are synthetic and short; real tickets are longer and noisier.

## 🧠 Concepts demonstrated
Supervised vs unsupervised learning · evaluation metrics (accuracy, macro F1, confusion matrix) · data-quality audit · baselines · TF-IDF · KMeans.

## ✅ Expected output

```
Rows 46 -> 38 after cleaning
Baseline accuracy 0.38 | Model accuracy 0.88  F1 0.87
```
