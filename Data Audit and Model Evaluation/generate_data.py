"""
generate_data.py
----------------
Creates tickets_raw.csv: a deliberately messy support-ticket dataset.

Raw data design (46 rows):
  * 38 genuine, unique tickets  (Billing 14 / Technical 13 / Account 11)
  *  5 duplicate tickets        (re-typed with different casing / spacing)
  *  3 incomplete tickets       (missing text or category)
  * Inconsistent casing in both the text and the category columns
  * 5 missing values in total   (3 on incomplete tickets + 2 on duplicate copies)

Run:  python generate_data.py
"""
import pandas as pd

BILLING = [
    "I was charged twice for my monthly subscription",
    "My invoice shows the wrong amount this month",
    "Please refund the payment for my cancelled order",
    "The credit card payment keeps failing at checkout",
    "I need a copy of my invoice for last quarter",
    "Why was I billed after I cancelled my plan",
    "Discount code was not applied to my bill",
    "Update the billing address on my invoice",
    "I see an unknown charge on my card statement",
    "Request a refund for the annual plan renewal",
    "Tax is calculated incorrectly on my invoice",
    "My payment was deducted but the order is pending",
    "Can I switch to yearly billing to save money",
    "I was overcharged compared to the price I was quoted",
]

TECHNICAL = [
    "The app crashes every time I open the dashboard",
    "Error 500 appears when I upload a file",
    "The website is very slow and pages keep timing out",
    "Export to PDF button does nothing",
    "Mobile app freezes after the latest update",
    "API returns a timeout error for large requests",
    "Notifications are not showing up on my phone",
    "The search feature returns no results",
    "Cannot connect to the server from the VPN",
    "Video playback keeps buffering and stuttering",
    "Bug in the report page, charts do not load",
    "Sync between my laptop and phone is broken",
    "Installation fails with a missing dependency error",
]

ACCOUNT = [
    "I forgot my password and cannot log in",
    "Please change the email address on my account",
    "My account is locked after too many login attempts",
    "How do I enable two factor authentication",
    "I want to delete my account and personal data",
    "Unable to reset my password, no email received",
    "Add a new team member to my account",
    "Update my profile name and phone number",
    "I did not receive the verification email for signup",
    "Transfer ownership of the account to my colleague",
    "My username was changed without my permission",
]

# (text, category) pairs, casing varied on purpose so the raw file looks messy
CASING = [str.lower, str.upper, str.title, lambda s: s]
CAT_STYLE = [str.lower, str.upper, str.title, lambda s: s]


def mess(text, category, i):
    return CASING[i % 4](text), CAT_STYLE[(i + 1) % 4](category)


def main():
    base = (
        [(t, "Billing") for t in BILLING]
        + [(t, "Technical") for t in TECHNICAL]
        + [(t, "Account") for t in ACCOUNT]
    )

    # 38 unique tickets, interleaved so the file does not look sorted by class
    rows = []
    order = [(j * 7) % len(base) for j in range(len(base))]
    for i, idx in enumerate(order):
        rows.append(mess(*base[idx], i))

    # 5 duplicates (re-typed: different casing / stray spaces).
    # Two of them also lose their category -> 2 missing values.
    dup_ids = [0, 8, 15, 22, 30]
    for k, idx in enumerate(dup_ids):
        text, cat = base[idx]
        dup_text = "  " + (text.upper() if k % 2 == 0 else text.lower()) + " "
        dup_cat = None if k in (1, 3) else cat.upper()
        rows.append((dup_text, dup_cat))

    # 3 incomplete tickets (3 more missing values)
    rows.append((None, "Billing"))
    rows.append(("The invoice page will not open", None))
    rows.append((None, "Account"))

    df = pd.DataFrame(rows, columns=["text", "category"])
    # deterministic shuffle so duplicates are scattered through the file
    df = df.sample(frac=1, random_state=7).reset_index(drop=True)
    df.to_csv("tickets_raw.csv", index=False)
    print(f"tickets_raw.csv written: {len(df)} rows, "
          f"{int(df.isna().sum().sum())} missing cells")


if __name__ == "__main__":
    main()
