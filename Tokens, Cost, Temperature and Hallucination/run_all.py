"""
run_all.py - run the four experiments and write results.md

    python run_all.py
Parts that need an API key or internet and cannot run are marked NOT RUN. Nothing is invented.
"""
from datetime import date

import part1_tokens, part2_cost, part3_temperature, part4_hallucination

SECTIONS = [
    ("1. Tokens and words per token", part1_tokens),
    ("2. Monthly cost estimate", part2_cost),
    ("3. Temperature 0 vs 1.0 (5 runs each)", part3_temperature),
    ("4. Hallucination with and without 'say I don't know'", part4_hallucination),
]


def main():
    lines = ["# Task 3 - Results", f"_Generated {date.today()}_\n"]
    for title, module in SECTIONS:
        md, status = module.run()
        print(f"\n{'=' * 70}\n  {title}   [{status}]\n{'=' * 70}")
        print(md or status)
        lines += [f"## {title}", f"**Status:** {status}\n", md or "_No data: run again with the missing access._", ""]
    with open("results.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\nSaved results.md")


if __name__ == "__main__":
    main()
