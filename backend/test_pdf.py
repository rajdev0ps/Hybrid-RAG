from pypdf import PdfReader

reader = PdfReader("data/linkedin.pdf")
print("Pages:", len(reader.pages))
print("First page text snippet:", reader.pages[0].extract_text()[:200])