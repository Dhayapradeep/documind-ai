
from pypdf import PdfReader
from io import BytesIO


def extract_text_from_pdf(file_content):
    """
    Extract text from every page of a PDF.
    """

    pdf_file = BytesIO(file_content)

    reader = PdfReader(pdf_file)

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():
            extracted_pages.append({
                "page_number": page_number,
                "text": text.strip()
            })

    return extracted_pages


def create_chunks(extracted_pages, chunk_size=1000, overlap=150):
    """
    Divide extracted text into smaller chunks.
    """

    chunks = []

    for page in extracted_pages:

        text = page["text"]
        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:
                chunks.append({
                    "chunk_id": len(chunks),
                    "page_number": page["page_number"],
                    "text": chunk
                })

            if end >= len(text):
                break

            start = end - overlap

    return chunks
