import pdfplumber
import io

def extract_text_from_pdf(file_bytes):
    text_parts = []
    
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    
    full_text = "\n".join(text_parts)
    
    # Clean the text
    lines = [line.strip() for line in full_text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    
    return cleaned