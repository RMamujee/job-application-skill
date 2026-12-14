"""Render a one-page cover letter PDF from a letter.json file.

Usage: python scripts/make_cover_letter.py letter.json

letter.json keys:
  company      "Acme Corp"
  role         "Finance Intern"            (optional, not printed)
  team_line    "University Recruiting"     (optional second address line)
  salutation   "Dear Acme Recruiting Team,"
  date         "January 5, 2027"           (optional, defaults to today)
  paragraphs   ["...", "..."]

Name, contact line and output folder come from config.json. Writes
<output_dir>/<Name>_Cover_Letter_<Company>_<YYYY-MM-DD>.pdf and exits non-zero if the letter
does not fit on one page (shorten the paragraphs and run it again).
"""
import datetime
import html
import json
import os
import re
import sys

import fitz  # PyMuPDF

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
config_path = os.environ.get("INTERNSHIP_SKILL_CONFIG") or os.path.join(ROOT, "config.json")
if not os.path.exists(config_path):
    sys.exit(f"no config at {config_path}: copy config.example.json to config.json and fill it in")
with open(config_path, encoding="utf-8") as f:
    config = json.load(f)
if len(sys.argv) != 2:
    sys.exit("usage: python scripts/make_cover_letter.py letter.json")
with open(sys.argv[1], encoding="utf-8") as f:
    spec = json.load(f)

name = config["name"]
today = datetime.date.today()
date = spec.get("date") or f"{today:%B} {today.day}, {today.year}"
e = html.escape

address = [f"<b>{e(spec['company'])}</b>"]
if spec.get("team_line"):
    address.append(e(spec["team_line"]))
body = "".join(f'<p class="body">{e(p)}</p>' for p in spec["paragraphs"])
doc_html = f"""
<p class="name">{e(name.upper())}</p>
<p class="contact">{e(config.get("contact_line", ""))}</p>
<hr/>
<p class="line gap">{e(date)}</p>
<p class="line gap">{"<br/>".join(address)}</p>
<p class="line gap">{e(spec["salutation"])}</p>
{body}
<p class="line gap">Sincerely,<br/>{e(name)}</p>
"""
css = """
* { font-family: 'Times New Roman', Times, serif; font-size: 11pt; line-height: 1.2; }
p { margin: 0; }
.name { font-size: 22pt; line-height: 1; }
.contact { font-size: 10pt; color: #454545; margin-top: 2pt; }
hr { border: none; border-top: 0.75pt solid #454545; margin: 6pt 0 0 0; }
.gap { margin-top: 13pt; }
.body { margin-top: 13pt; text-align: justify; }
"""

MARGIN = 54  # 0.75 inch
out = fitz.open()
page = out.new_page(width=612, height=792)  # US Letter
box = fitz.Rect(MARGIN, MARGIN, 612 - MARGIN, 792 - MARGIN)
spare, _scale = page.insert_htmlbox(box, doc_html, css=css, scale_low=1)
if spare < 0:
    sys.exit("letter does not fit on one page: shorten it and run again")
out.set_metadata({"title": f"{name} Cover Letter", "author": name})

slug = lambda s: re.sub(r"[^A-Za-z0-9]+", "", s)
out_dir = config.get("output_dir") or ROOT
path = os.path.join(out_dir, f"{'_'.join(slug(w) for w in name.split())}_Cover_Letter_{slug(spec['company'])}_{today.isoformat()}.pdf")
out.save(path, garbage=4, deflate=True)
print(path.replace(os.sep, "/"), "| 1 page | spare height:", round(spare), "pt")
