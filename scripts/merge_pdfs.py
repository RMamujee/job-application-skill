"""Merge PDFs into one file, for portals that want the resume and cover letter as one upload.

Usage: python scripts/merge_pdfs.py out.pdf first.pdf second.pdf [...]
"""
import os
import sys

from _common import utf8_console

utf8_console()
try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit("PyMuPDF is not installed. Install it with this Python: -m pip install PyMuPDF")

if len(sys.argv) < 4:
    sys.exit("usage: python scripts/merge_pdfs.py out.pdf first.pdf second.pdf [...]")
target = os.path.abspath(sys.argv[1])
sources = [os.path.abspath(src) for src in sys.argv[2:]]
if any(os.path.normcase(src) == os.path.normcase(target) for src in sources):
    sys.exit("ERR the output file is also one of the inputs: choose a different output name")
for src in sources:
    if not os.path.isfile(src):
        sys.exit(f"ERR no such file: {src}")
out = fitz.open()
try:
    for src in sources:
        with fitz.open(src) as doc:
            out.insert_pdf(doc)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    out.save(target, garbage=4, deflate=True)
except Exception as err:
    sys.exit(f"ERR could not merge ({err})")
print(target.replace(os.sep, "/"), "|", len(out), "pages")
