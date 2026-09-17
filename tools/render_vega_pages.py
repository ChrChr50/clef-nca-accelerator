from pathlib import Path

import pypdfium2 as pdfium


source = Path(r"C:\Users\skywa\Downloads\1-s2.0-S0303264723000217-main (1).pdf")
output_dir = Path(r"C:\Users\skywa\Documents\ChatGPT\Clef Processor\tmp\pdfs\vega_pages")
output_dir.mkdir(parents=True, exist_ok=True)

document = pdfium.PdfDocument(source)
for page_number in (3, 5, 8, 9, 10, 11, 12, 13):
    page = document[page_number - 1]
    destination = output_dir / f"page-{page_number}.png"
    page.render(scale=2.0).to_pil().save(destination)
    print(destination)
