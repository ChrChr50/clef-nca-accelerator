from pathlib import Path
import pypdfium2 as pdfium


source = Path(r"C:\Users\skywa\Downloads\(Categories) A. H. Louie - More Than Life Itself_ A Synthetic Continuation in Relational Biology-Ontos Verlag (2009).pdf")
output_dir = Path(r"C:\Users\skywa\Documents\ChatGPT\Clef Processor\tmp\pdfs\louie_pages")
output_dir.mkdir(parents=True, exist_ok=True)

document = pdfium.PdfDocument(source)
for page_number in (225, 226, 227, 248, 249, 250, 251, 284, 285):
    page = document[page_number - 1]
    image = page.render(scale=2.5).to_pil()
    destination = output_dir / f"page-{page_number}.png"
    image.save(destination)
    print(destination)
