from pypdf import PdfReader

pdf_path = "extracted/60036419464_MAY_50_100.pdf"

reader = PdfReader(pdf_path)

print("Total pages:", len(reader.pages))

for i in range(5):
    print("\n")
    print("PAGE:", i + 1)
    print("-" * 50)

    text = reader.pages[i].extract_text()

    print(text[:3000])