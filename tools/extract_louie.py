from pathlib import Path
from pypdf import PdfReader


source = Path(r"C:\Users\skywa\Downloads\(Categories) A. H. Louie - More Than Life Itself_ A Synthetic Continuation in Relational Biology-Ontos Verlag (2009).pdf")
output = Path(r"C:\Users\skywa\Documents\ChatGPT\Clef Processor\tmp\pdfs\louie_full_paginated.txt")
output.parent.mkdir(parents=True, exist_ok=True)

reader = PdfReader(source)
with output.open("w", encoding="utf-8", newline="\n") as stream:
    for page_number, page in enumerate(reader.pages, 1):
        stream.write(f"\n\n===== PDF PAGE {page_number} =====\n\n")
        stream.write(page.extract_text() or "[NO EXTRACTABLE TEXT]")

print(f"pages={len(reader.pages)}")
print(f"output={output}")
print(f"bytes={output.stat().st_size}")
