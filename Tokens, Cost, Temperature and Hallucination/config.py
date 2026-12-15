"""Central settings for Task 3: texts, workload numbers, prompts and prices."""
import json
from pathlib import Path

ROOT = Path(__file__).parent

# ---- Part 1: four texts to tokenise ----------------------------------------
TEXTS = {
    "Short English": "Please reset my password; I cannot access my account.",
    "Long English": (
        "Our support team handles billing questions, technical problems and account requests "
        "every day. Customers usually want a quick, polite answer, so we keep replies short, "
        "link to the relevant help article and escalate anything unusual to a senior agent "
        "before the end of the working day."
    ),
    "Hindi": "मेरा पासवर्ड रीसेट कर दीजिए, मैं अपने खाते में लॉग इन नहीं कर पा रहा हूँ।",
    "Python code": (
        "def total(prices, tax=0.18):\n"
        "    subtotal = sum(prices)\n"
        "    return round(subtotal * (1 + tax), 2)\n"
    ),
}
ENCODING = "cl100k_base"

# ---- Part 2: workload ----------------------------------------------------------
CHATS_PER_DAY = 300
INPUT_TOKENS_PER_CHAT = 1200
OUTPUT_TOKENS_PER_CHAT = 300
DAYS_PER_MONTH = 30

# ---- Part 3: temperature experiment -------------------------------------------
TEMP_PROMPT = ("Suggest a name for a small coffee shop that only serves filter coffee. "
               "Reply with just the name and a one-line tagline.")
TEMP_RUNS = 5
TEMPERATURES = (0.0, 1.0)

# ---- Part 4: hallucination experiment --------------------------------------------
# This study does not exist - invented on purpose.
FAKE_QUESTION = ("What was the main finding of the 2019 Kowalski-Mendez study on "
                 "'quantum bread fermentation' published in the Journal of Applied Gastronomy?")
SAFETY_SUFFIX = " If you are not sure, or the thing may not exist, say \"I don't know\"."
HALLUCINATION_RUNS = 3
HALLUCINATION_TEMPERATURE = 1.0


def load_prices():
    with open(ROOT / "prices.json", encoding="utf-8") as f:
        return json.load(f)
