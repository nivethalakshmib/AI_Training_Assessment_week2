"""Part 3 - run one prompt 5 times at temperature 0 and 1.0 and compare the variation."""
from difflib import SequenceMatcher
from itertools import combinations

import llm_client
from config import TEMP_PROMPT, TEMP_RUNS, TEMPERATURES


def variation(replies):
    """Unique replies and mean pairwise text similarity (1.0 = identical)."""
    sims = [SequenceMatcher(None, a, b).ratio() for a, b in combinations(replies, 2)]
    return {"unique": len(set(replies)), "runs": len(replies),
            "similarity": sum(sims) / len(sims) if sims else 1.0}


def collect():
    return {t: [llm_client.generate(TEMP_PROMPT, t) for _ in range(TEMP_RUNS)] for t in TEMPERATURES}


def to_markdown(results):
    out = [f"Prompt: *{TEMP_PROMPT}*   |   model: `{llm_client.model_name()}`\n",
           "| Temperature | Unique replies | Mean similarity | Reply 1 | Reply 2 | Reply 3 | Reply 4 | Reply 5 |",
           "|---:|---:|---:|---|---|---|---|---|"]
    for t, replies in results.items():
        v = variation(replies)
        cells = " | ".join(r.replace("\n", " / ").replace("|", "/") for r in replies)
        out.append(f"| {t} | {v['unique']} / {v['runs']} | {v['similarity']:.2f} | {cells} |")
    return "\n".join(out)


def run():
    try:
        return to_markdown(collect()), "ok"
    except llm_client.NoAPIKey as exc:
        return None, f"NOT RUN - {exc}"


if __name__ == "__main__":
    md, status = run()
    print(md or status)
