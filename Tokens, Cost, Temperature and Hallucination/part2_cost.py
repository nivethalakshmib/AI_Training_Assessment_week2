"""Part 2 - monthly cost for 300 chats/day x (1200 input + 300 output tokens)."""
from config import (CHATS_PER_DAY, DAYS_PER_MONTH, INPUT_TOKENS_PER_CHAT,
                    OUTPUT_TOKENS_PER_CHAT, load_prices)


def monthly_tokens():
    chats = CHATS_PER_DAY * DAYS_PER_MONTH
    return chats * INPUT_TOKENS_PER_CHAT, chats * OUTPUT_TOKENS_PER_CHAT


def monthly_cost(price_in_per_m, price_out_per_m):
    """cost = tokens / 1,000,000 x price-per-million, for input and output separately."""
    tin, tout = monthly_tokens()
    cin, cout = tin / 1e6 * price_in_per_m, tout / 1e6 * price_out_per_m
    return cin, cout, cin + cout


def to_markdown(prices):
    tin, tout = monthly_tokens()
    cur = prices["currency"]
    out = [f"Workload: {CHATS_PER_DAY} chats/day x {DAYS_PER_MONTH} days = {CHATS_PER_DAY * DAYS_PER_MONTH:,} chats/month "
           f"-> {tin:,} input tokens + {tout:,} output tokens.\n",
           f"| Model | Input price ({cur}/1M) | Output price ({cur}/1M) | Input cost | Output cost | **Monthly total** |",
           "|---|---:|---:|---:|---:|---:|"]
    for m in prices["models"]:
        cin, cout, total = monthly_cost(m["input"], m["output"])
        out.append(f"| {m['name']} | {m['input']:.2f} | {m['output']:.2f} | "
                   f"{cin:,.2f} | {cout:,.2f} | **{total:,.2f}** |")
    return "\n".join(out)


def run():
    prices = load_prices()
    md = to_markdown(prices)
    if prices.get("placeholder"):
        md += "\n\n> WARNING: prices.json still holds PLACEHOLDER prices. Replace them with your trainer's prices."
    return md, "ok" if not prices.get("placeholder") else "ran with PLACEHOLDER prices"


if __name__ == "__main__":
    print(run()[0])
