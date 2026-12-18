"""Render a one-page cover letter PDF from a letter.json file.

Usage: python scripts/make_cover_letter.py letter.json

letter.json keys:
  company      "Acme Corp"
  role         "Finance Intern"            (optional, used in the file name, not printed)
  team_line    "University Recruiting"     (optional second address line)
  salutation   "Dear Acme Recruiting Team,"
  date         "January 5, 2027"           (optional, defaults to today)
  paragraphs   ["...", "..."]

Name, contact line and output folder come from config.json. Writes
<output_dir>/<Name>_Cover_Letter_<Company>_<Role>_<YYYY-MM-DD>.pdf and exits non-zero if the letter
does not fit on one page (shorten the paragraphs and run it again).
"""
import datetime
import html
import os
import re
import sys
import unicodedata

from _common import load_config, read_input, utf8_console

utf8_console()
try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit("PyMuPDF is not installed. Install it with this Python: -m pip install PyMuPDF")

if len(sys.argv) != 2:
    sys.exit("usage: python scripts/make_cover_letter.py letter.json")
config = load_config()
spec = read_input(sys.argv[1], dict)
for key in ("company", "salutation"):
    if not isinstance(spec.get(key), str) or not spec[key].strip():
        sys.exit(f'letter.json needs "{key}" as text')
paragraphs = spec.get("paragraphs")
if not isinstance(paragraphs, list) or not paragraphs or not all(isinstance(p, str) and p.strip() for p in paragraphs):
    sys.exit('letter.json needs "paragraphs" as a list of text paragraphs')

name = str(config.get("name") or "").strip()
if not name:
    sys.exit('config.json needs "name": the applicant\'s full name')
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


def slug(text):
    # "Société" becomes "Societe" rather than losing its accented letters.
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9]+", "", plain) or "Letter"


out_dir = config["output_dir"]
os.makedirs(out_dir, exist_ok=True)
# The role is part of the name so that two roles at one company do not overwrite each other.
parts = [*(slug(w) for w in name.split()), "Cover", "Letter", slug(spec["company"])]
if isinstance(spec.get("role"), str) and spec["role"].strip():
    parts.append(slug(spec["role"])[:40])
file_name = "_".join(parts + [today.isoformat()]) + ".pdf"
path = os.path.join(out_dir, file_name)
try:
    out.save(path, garbage=4, deflate=True)
except Exception as err:
    sys.exit(f"cannot write {path} ({err}): if the file is open in a PDF viewer, close it and run this again")
print(path.replace(os.sep, "/"), "| 1 page | spare height:", round(spare), "pt")
