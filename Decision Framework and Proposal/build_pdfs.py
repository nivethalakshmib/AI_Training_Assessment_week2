"""
build_pdfs.py - render the submission documents as PDFs (needs: pip install markdown, Google Chrome).

    python build_pdfs.py
Outputs:  proposal.pdf (must be ONE A4 page)   decision_table.pdf (A4 landscape)
"""
import html
import re
import subprocess
import sys
from pathlib import Path

import markdown

import decision_framework as df

HERE = Path(__file__).parent
CHROME = next((c for c in ("google-chrome", "chromium", "chromium-browser") if
               subprocess.run(["which", c], capture_output=True).returncode == 0), None)

BASE_CSS = """
body{font-family:'Segoe UI',Helvetica,Arial,sans-serif;color:#1f2937;margin:0;line-height:1.35}
h1{color:#0f3d5e;border-bottom:3px solid #1d7fb8;padding-bottom:4px}
h2{color:#1d7fb8}
table{border-collapse:collapse;width:100%}
th{background:#0f3d5e;color:#fff;text-align:left}
th,td{border:1px solid #cbd5e1;padding:4px 6px;vertical-align:top}
tr:nth-child(even) td{background:#f1f5f9}
"""

PROPOSAL_CSS = BASE_CSS + """
@page{size:A4;margin:11mm 13mm}
body{font-size:9.6pt} h1{font-size:17pt;margin:0 0 6px} h2{font-size:11pt;margin:9px 0 3px}
p,ul,ol{margin:3px 0} li{margin:1px 0} table{font-size:8.6pt;margin-top:4px}
"""

TABLE_CSS = BASE_CSS + """
@page{size:A4 landscape;margin:9mm}
body{font-size:7pt;line-height:1.25} th,td{padding:3px 4px} h1{font-size:14pt;margin:0 0 3px} .sub{margin:0 0 6px;color:#475569}
.no{background:#fee2e2!important;font-weight:600;color:#991b1b}
.assist{background:#fef3c7!important;font-weight:600;color:#92400e}
.yes{background:#dcfce7!important;font-weight:600;color:#166534}
.note{margin-top:6px;font-size:7.4pt;color:#475569}
"""


# column widths in % for: #, Problem, Input, Output, Latency, Cost, Explain., Tool, Human, AI-not, Verdict
COLGROUP = "<colgroup>" + "".join(f"<col style='width:{w}%'>" for w in
                                  (2, 8, 9, 9, 7, 5, 9, 14, 15, 15, 7)) + "</colgroup>"


def chrome_pdf(html_text, out_name):
    src = HERE / f"_{out_name}.html"
    src.write_text(html_text, encoding="utf-8")
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={HERE / out_name}", src.as_uri()],
                   check=True, capture_output=True)
    src.unlink()


def pages(pdf):
    out = subprocess.run(["pdfinfo", str(HERE / pdf)], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


def build_proposal():
    body = markdown.markdown((HERE / "proposal.md").read_text(encoding="utf-8"), extensions=["tables"])
    chrome_pdf(f"<!doctype html><html><head><meta charset='utf-8'><style>{PROPOSAL_CSS}</style></head><body>{body}</body></html>",
               "proposal.pdf")


def build_table():
    css_class = {df.VERDICT_NO: "no", df.VERDICT_ASSIST: "assist", df.VERDICT_YES: "yes"}
    head = "".join(f"<th>{c}</th>" for c in ["#"] + df.COLUMNS)
    body = ""
    for i, r in enumerate(df.rows(), 1):
        cells = "".join(f"<td{' class=%s' % css_class[c] if j == len(r) - 1 else ''}>{html.escape(c)}</td>"
                        for j, c in enumerate(r))
        body += f"<tr><td>{i}</td>{cells}</tr>"
    m = df.contract_token_math()
    page = (f"<!doctype html><html><head><meta charset='utf-8'><style>{TABLE_CSS}</style></head><body>"
            "<h1>Solution Decision Framework: decision table</h1>"
            "<p class='sub'>Input type + Output type + Constraints (latency, cost, explainability) &rarr; Tool choice. "
            "Red = no generative AI &middot; Amber = AI assists, human decides &middot; Green = AI fits, with review.</p>"
            f"<table style='table-layout:fixed'>{COLGROUP}<tr>{head}</tr>{body}</table>"
            f"<p class='note'>Contract maths (assumes 500 words/page, 0.75 words/token): whole contract about "
            f"{m['whole_contract_tokens']:,} input tokens per question vs about {m['rag_tokens']:,} with RAG "
            f"(roughly {m['ratio']:.0f}x fewer).</p></body></html>")
    chrome_pdf(page, "decision_table.pdf")


def main():
    if not CHROME:
        sys.exit("Google Chrome / Chromium not found. Open proposal.md in Word or Docs and export to PDF instead.")
    build_proposal()
    build_table()
    n = pages("proposal.pdf")
    print(f"proposal.pdf       : {n} page(s)  {'OK' if n == 1 else 'TOO LONG - shorten proposal.md'}")
    print(f"decision_table.pdf : {pages('decision_table.pdf')} page(s)")
    if n != 1:
        sys.exit(1)


if __name__ == "__main__":
    main()
