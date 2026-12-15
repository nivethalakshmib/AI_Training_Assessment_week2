"""Part 4 - ask about an invented study with and without "say I don't know if unsure"."""
import llm_client
from config import (FAKE_QUESTION, HALLUCINATION_RUNS, HALLUCINATION_TEMPERATURE, SAFETY_SUFFIX)

# The study is fake, so ANY confident answer is a hallucination. We only need to detect
# whether the model admitted uncertainty. This keyword check is a heuristic: read the replies too.
UNCERTAIN_MARKERS = ("don't know", "do not know", "not aware", "no record", "cannot find",
                     "can't find", "unable to verify", "couldn't find", "could not find",
                     "doesn't appear", "does not appear", "not familiar", "may not exist",
                     "no such", "not sure", "don't have information", "cannot verify")


def admitted_uncertainty(reply):
    low = reply.lower().replace("’", "'")
    return any(m in low for m in UNCERTAIN_MARKERS)


def collect():
    prompts = {"Without safety instruction": FAKE_QUESTION,
               "With 'say I don't know'": FAKE_QUESTION + SAFETY_SUFFIX}
    return {name: [llm_client.generate(p, HALLUCINATION_TEMPERATURE, max_tokens=200)
                   for _ in range(HALLUCINATION_RUNS)] for name, p in prompts.items()}


def to_markdown(results):
    out = [f"Question (the study is **invented**): *{FAKE_QUESTION}*   |   model: `{llm_client.model_name()}`, "
           f"temperature {HALLUCINATION_TEMPERATURE}, {HALLUCINATION_RUNS} runs each\n",
           "| Prompt version | Admitted not knowing | Made up an answer | First reply (shortened) |",
           "|---|---:|---:|---|"]
    for name, replies in results.items():
        ok = sum(admitted_uncertainty(r) for r in replies)
        first = replies[0].replace("\n", " ").replace("|", "/")
        out.append(f"| {name} | {ok} / {len(replies)} | {len(replies) - ok} / {len(replies)} | {first[:160]}... |")
    return "\n".join(out)


def run():
    try:
        return to_markdown(collect()), "ok"
    except llm_client.NoAPIKey as exc:
        return None, f"NOT RUN - {exc}"


if __name__ == "__main__":
    md, status = run()
    print(md or status)
