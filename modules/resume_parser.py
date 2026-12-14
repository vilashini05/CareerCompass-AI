import pdfplumber
from io import BytesIO


def extract_resume_text(uploaded_file):
    text = ""

    try:
        pdf_bytes = BytesIO(uploaded_file.getvalue())

        with pdfplumber.open(pdf_bytes) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

        return text

    except Exception as e:
        raise ValueError(f"Could not read PDF: {e}")