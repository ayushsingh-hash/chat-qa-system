from pypdf import PdfReader

reader = PdfReader(
    "extracted/60036419464_MAY_50_100.pdf"
)

text = ""

for page in reader.pages:
    text += page.extract_text()

print(text[:5000])