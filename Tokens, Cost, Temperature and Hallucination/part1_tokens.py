"""Part 1 - count tokens for 4 texts with tiktoken and compute words per token."""
from config import ENCODING, TEXTS


def get_encoder(name=ENCODING):
    import tiktoken
    return tiktoken.get_encoding(name)   # downloads the vocabulary file on first use


def analyse(texts, encoder):
    rows = []
    for label, text in texts.items():
        words, tokens = len(text.split()), len(encoder.encode(text))
        rows.append({"text": label, "chars": len(text), "words": words, "tokens": tokens,
                     "words_per_token": words / tokens, "tokens_per_word": tokens / words})
    return rows


def to_markdown(rows):
    out = ["| Text | Characters | Words | Tokens | Words / token | Tokens / word |",
           "|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        out.append(f"| {r['text']} | {r['chars']} | {r['words']} | {r['tokens']} | "
                   f"{r['words_per_token']:.2f} | {r['tokens_per_word']:.2f} |")
    return "\n".join(out)


def run():
    try:
        rows = analyse(TEXTS, get_encoder())
    except Exception as exc:
        return None, f"NOT RUN - tiktoken could not load '{ENCODING}' ({type(exc).__name__}). Needs internet once."
    return to_markdown(rows), "ok"


if __name__ == "__main__":
    md, status = run()
    print(md or status)
