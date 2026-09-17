from pathlib import Path

import pypdfium2 as pdfium


source = Path(
    r"C:\Users\skywa\Downloads\a-biochemically-realisable-relational-model-of-the-self-3t3as3edd5 (3).pdf"
)
output_dir = Path(
    r"C:\Users\skywa\Documents\ChatGPT\Clef Processor\tmp\pdfs\hofmeyr_pages"
)
output_dir.mkdir(parents=True, exist_ok=True)

document = pdfium.PdfDocument(source)
for page_number in (5, 9, 10, 11, 12, 13, 14, 18):
    page = document[page_number - 1]
    destination = output_dir / f"page-{page_number}.png"
    page.render(scale=2.0).to_pil().save(destination)
    print(destination)
