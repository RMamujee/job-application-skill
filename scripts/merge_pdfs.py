"""Merge PDFs into one file, for portals that want the resume and cover letter as one upload.

Usage: python scripts/merge_pdfs.py out.pdf first.pdf second.pdf [...]
"""
import sys

import fitz  # PyMuPDF

if len(sys.argv) < 4:
    sys.exit("usage: python scripts/merge_pdfs.py out.pdf first.pdf second.pdf [...]")
out = fitz.open()
for src in sys.argv[2:]:
    with fitz.open(src) as doc:
        out.insert_pdf(doc)
out.save(sys.argv[1], garbage=4, deflate=True)
print(sys.argv[1], "|", len(out), "pages")
