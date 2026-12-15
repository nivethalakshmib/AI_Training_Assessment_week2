"""
semantic_search.py
------------------
Task 2: Embeddings and Semantic Search (Yoho FAQ assistant)

  * cosine_similarity(a, b)      - implemented by hand with numpy
  * semantic_search(query, k=3)  - embed the query, rank FAQs by cosine similarity
  * keyword_search(query)        - classic exact-word matching baseline
  * prints + saves a  Query | Keyword result | Semantic result  comparison table

Run:  python semantic_search.py                  # MiniLM if available, else offline stand-in
      python semantic_search.py --backend minilm # force the real model
"""
import argparse
import numpy as np

from embedders import content_words, get_embedder
from faq_data import FAQS, TEST_QUERIES, WHY

_embedder = None
_faq_vectors = None


# ----------------------------------------------------------- 1. cosine similarity
def cosine_similarity(a, b):
    """cos(theta) = (a . b) / (|a| * |b|); returns 0.0 if either vector is all zeros."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom else 0.0


# ----------------------------------------------------------- 2. index the FAQs
def build_index(backend="auto"):
    """Embed the 12 FAQ questions once and keep the vectors in memory."""
    global _embedder, _faq_vectors
    _embedder = get_embedder(backend)
    _faq_vectors = _embedder.encode([f["question"] for f in FAQS])
    return _embedder


# ----------------------------------------------------------- 3. the two searches
def semantic_search(query, top_k=3):
    """Return the top_k FAQs as (score, faq) ordered by cosine similarity."""
    q_vec = _embedder.encode([query])[0]
    scored = [(cosine_similarity(q_vec, v), faq) for v, faq in zip(_faq_vectors, FAQS)]
    return sorted(scored, key=lambda s: s[0], reverse=True)[:top_k]


def keyword_search(query):
    """Exact word overlap (stop-words removed). Returns [(matches, faq)] for matches > 0."""
    q_words = set(content_words(query))
    scored = []
    for faq in FAQS:
        overlap = q_words & set(content_words(faq["question"]))
        if overlap:
            scored.append((len(overlap), faq))
    return sorted(scored, key=lambda s: s[0], reverse=True)


# ----------------------------------------------------------- 4. demo / report
def short(faq):
    return f"#{faq['id']} {faq['question']}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=["auto", "minilm", "offline"], default="auto")
    args = parser.parse_args()

    embedder = build_index(args.backend)
    print("=" * 74)
    print(f"  Embedding backend : {embedder.name}")
    print(f"  FAQs indexed      : {len(FAQS)}   vector size: {_faq_vectors.shape[1]}")
    print("=" * 74)

    rows = []
    for t in TEST_QUERIES:
        q, expected = t["query"], t["expected"]
        kw = keyword_search(q)
        sem = semantic_search(q, top_k=3)

        print(f"\nQuery: \"{q}\"" + ("   (bonus)" if t.get("bonus") else ""))
        print("  Keyword :", short(kw[0][1]) + f"  [{kw[0][0]} word match]" if kw else "no match")
        print("  Semantic:")
        for rank, (score, faq) in enumerate(sem, 1):
            print(f"     {rank}. {score:.3f}  {short(faq)}")

        kw_ok = bool(kw) and kw[0][1]["id"] == expected
        sem_ok = sem[0][1]["id"] == expected
        verdict = ("Semantic wins" if sem_ok and not kw_ok
                   else "Both correct" if sem_ok and kw_ok
                   else "Keyword wins" if kw_ok else "Both missed")
        print(f"  -> {verdict}")
        rows.append((q, short(kw[0][1]) if kw else "No match", f"{short(sem[0][1])} ({sem[0][0]:.2f})", verdict, kw_ok, sem_ok))

    # --- comparison table (markdown) -------------------------------------------
    table = ["| Query | Keyword result | Semantic result | Verdict |", "|---|---|---|---|"]
    table += [f"| {q} | {k} | {s} | {v} |" for q, k, s, v, *_ in rows]
    print("\n" + "=" * 74 + "\n  COMPARISON TABLE\n" + "=" * 74)
    print("\n".join(table))

    wins = [r for r in rows if r[5] and not r[4]]
    print("\n" + "=" * 74 + f"\n  WHERE SEMANTIC SEARCH WINS ({len(wins)} queries)\n" + "=" * 74)
    for i, r in enumerate(wins, 1):
        print(f"{i}. \"{r[0]}\"\n   {WHY.get(r[0], 'Meaning matched even though the words did not.')}\n")

    with open("results.md", "w") as f:
        f.write(f"# Results\n\n**Backend:** {embedder.name}\n\n" + "\n".join(table) + "\n\n## Where semantic search wins\n")
        for i, r in enumerate(wins, 1):
            f.write(f"\n{i}. **\"{r[0]}\"** - {WHY.get(r[0], '')}\n")
    print("Saved results.md")


if __name__ == "__main__":
    main()
