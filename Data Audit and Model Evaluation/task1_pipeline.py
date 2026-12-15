"""
task1_pipeline.py
-----------------
Task 1: Data Audit and Model Evaluation (Yoho support-ticket triage)

Steps
  1. Audit tickets_raw.csv with pandas (missing %, duplicates, class balance)
  2. Clean it and write tickets_clean.csv plus a before/after summary
  3. Baseline (always predict the most common class) vs TF-IDF + LogisticRegression
  4. Accuracy, macro F1, confusion matrix for both + 3 misclassified tickets
  5. KMeans on the same TF-IDF vectors (no labels) vs the real categories

Run:  python generate_data.py && python task1_pipeline.py
"""
import json
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             adjusted_rand_score)
from sklearn.model_selection import cross_val_predict, train_test_split, StratifiedKFold

RANDOM_STATE = 42   # model / KMeans seed
SPLIT_SEED = 56     # train/test split seed (see README, "A note on the seed")
LABELS = ["Account", "Billing", "Technical"]
LINE = "=" * 62


def banner(title):
    print(f"\n{LINE}\n  {title}\n{LINE}")


# ----------------------------------------------------------------- 1. AUDIT
def audit(df, name):
    n = len(df)
    summary = {
        "rows": n,
        "missing_cells": int(df.isna().sum().sum()),
        "missing_pct": {c: round(100 * df[c].isna().mean(), 1) for c in df.columns},
        "duplicate_rows": int(df["text"].dropna().str.strip().str.lower()
                              .duplicated().sum()),
        "category_counts": df["category"].str.strip().str.title()
                             .value_counts(dropna=True).to_dict(),
        "category_spellings": sorted(df["category"].dropna().unique().tolist()),
    }
    banner(f"AUDIT - {name}")
    print(f"Rows ............... {summary['rows']}")
    print(f"Missing cells ...... {summary['missing_cells']}  {summary['missing_pct']} (% per column)")
    print(f"Duplicate tickets .. {summary['duplicate_rows']}  (ignoring case/spacing)")
    print(f"Category spellings . {len(summary['category_spellings'])} variants -> {summary['category_spellings']}")
    print(f"Category balance ... {summary['category_counts']}")
    return summary


# ----------------------------------------------------------------- 2. CLEAN
def clean(df):
    out = df.copy()
    out["text"] = out["text"].str.strip().str.replace(r"\s+", " ", regex=True).str.lower()
    out["category"] = out["category"].str.strip().str.title()
    # keep the complete copy of any duplicated ticket, then dedupe on the text
    out = out.assign(_incomplete=out.isna().any(axis=1)).sort_values(
        "_incomplete", kind="stable")
    out = out.dropna(subset=["text"]).drop_duplicates(subset="text", keep="first")
    out = out.dropna(subset=["category"]).drop(columns="_incomplete")
    return out.sort_index().reset_index(drop=True)


# ----------------------------------------------------------------- 4. REASONS
def explain(vec, clf, text, true_label, pred_label):
    """Plain-English reason for a wrong prediction."""
    vocab = vec.vocabulary_
    tokens = [w for w in text.replace(",", " ").split() if len(w) > 2]
    unseen = [w for w in tokens if w not in vocab]
    names = np.array(vec.get_feature_names_out())
    row = vec.transform([text]).toarray()[0]
    coef = clf.coef_[list(clf.classes_).index(pred_label)]
    top = [names[i] for i in np.argsort(row * coef)[::-1][:2]
           if row[i] > 0 and " " not in names[i]]
    if top:
        return (f"it shares words like {', '.join(repr(w) for w in top)} with "
                f"{pred_label} tickets in training, which outweighed the {true_label} signal")
    return (f"its distinctive words are rare in the small training split, so the "
            f"{true_label} signal was weak and the model leaned towards {pred_label}")


def main():
    raw = pd.read_csv("tickets_raw.csv")
    raw_stats = audit(raw, "BEFORE CLEANING")

    df = clean(raw)
    clean_stats = audit(df, "AFTER CLEANING")
    df.to_csv("tickets_clean.csv", index=False)

    before_after = pd.DataFrame({
        "metric": ["rows", "missing cells", "duplicates", "category spellings"],
        "before": [raw_stats["rows"], raw_stats["missing_cells"],
                   raw_stats["duplicate_rows"], len(raw_stats["category_spellings"])],
        "after": [clean_stats["rows"], clean_stats["missing_cells"],
                  clean_stats["duplicate_rows"], len(clean_stats["category_spellings"])],
    })
    before_after.to_csv("cleaning_summary.csv", index=False)
    banner("BEFORE / AFTER SUMMARY")
    print(before_after.to_string(index=False))

    # ------------------------------------------------------- 3. MODELS
    X_text, y = df["text"], df["category"]
    Xtr_t, Xte_t, ytr, yte = train_test_split(
        X_text, y, test_size=0.2, random_state=SPLIT_SEED, stratify=y)

    vec = TfidfVectorizer(ngram_range=(1, 2))
    Xtr = vec.fit_transform(Xtr_t)
    Xte = vec.transform(Xte_t)

    base = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
    model = LogisticRegression(max_iter=1000, C=10, random_state=RANDOM_STATE).fit(Xtr, ytr)

    results = {}
    banner("MODEL EVALUATION  (80/20 split, test size = %d)" % len(yte))
    for name, clf in [("Baseline (most common)", base), ("TF-IDF + LogisticRegression", model)]:
        pred = clf.predict(Xte)
        acc = accuracy_score(yte, pred)
        f1 = f1_score(yte, pred, average="macro", zero_division=0)
        cm = confusion_matrix(yte, pred, labels=LABELS)
        results[name] = {"accuracy": acc, "macro_f1": f1, "pred": pred}
        print(f"\n{name}\n  accuracy = {acc:.2f}   macro F1 = {f1:.2f}")
        print("  confusion matrix (rows = true, cols = predicted)")
        print(pd.DataFrame(cm, index=LABELS, columns=LABELS).to_string())

    # ------------------------------------------------------- misclassified
    banner("3 MISCLASSIFIED TICKETS")
    pred = results["TF-IDF + LogisticRegression"]["pred"]
    wrong = [(t, a, p, "test set") for t, a, p in zip(Xte_t, yte, pred) if a != p]
    if len(wrong) < 3:  # the test set is tiny, top up with cross-validated errors
        cv = cross_val_predict(
            LogisticRegression(max_iter=1000, C=10, random_state=RANDOM_STATE),
            vec.fit_transform(X_text), y,
            cv=StratifiedKFold(3, shuffle=True, random_state=RANDOM_STATE))
        seen = {w[0] for w in wrong}
        for t, a, p in zip(X_text, y, cv):
            if a != p and t not in seen and len(wrong) < 3:
                wrong.append((t, a, p, "3-fold CV"))
        vec.fit(Xtr_t)  # restore the vectoriser used by the final model
    for i, (t, a, p, src) in enumerate(wrong[:3], 1):
        print(f"{i}. \"{t}\"\n   true = {a} | predicted = {p}  [{src}]")
        print(f"   why: {explain(vec, model, t, a, p)}")

    # ------------------------------------------------------- 5. KMEANS
    banner("KMEANS (unsupervised, k = 3) vs REAL CATEGORIES")
    Xall = TfidfVectorizer(ngram_range=(1, 2)).fit_transform(X_text)
    km = KMeans(n_clusters=3, n_init=10, random_state=RANDOM_STATE).fit(Xall)
    ct = pd.crosstab(pd.Series(km.labels_, name="cluster"), y.rename("category"))
    print(ct.to_string())
    purity = ct.max(axis=1).sum() / ct.values.sum()
    ari = adjusted_rand_score(y, km.labels_)
    print("\nComparison:")
    print(f"1. KMeans never saw the labels, yet cluster purity is {purity:.2f} "
          f"(adjusted Rand index {ari:.2f}).")
    print("2. Clusters follow shared vocabulary (payment/invoice, error/app, "
          "password/account) so they partly match the real categories.")
    print("3. Clusters are not guaranteed to line up with the labels, so use them "
          "for exploration, and use the supervised model for routing.")

    # ------------------------------------------------------- SUMMARY
    banner("EXPECTED OUTPUT")
    b = results["Baseline (most common)"]
    m = results["TF-IDF + LogisticRegression"]
    print(f"Rows {raw_stats['rows']} -> {clean_stats['rows']} after cleaning")
    print(f"Baseline accuracy {b['accuracy']:.2f} | Model accuracy {m['accuracy']:.2f}  "
          f"F1 {m['macro_f1']:.2f}")

    with open("results.json", "w") as f:
        json.dump({"rows_before": raw_stats["rows"], "rows_after": clean_stats["rows"],
                   "baseline_accuracy": round(b["accuracy"], 2),
                   "model_accuracy": round(m["accuracy"], 2),
                   "model_macro_f1": round(m["macro_f1"], 2)}, f, indent=2)


if __name__ == "__main__":
    main()
