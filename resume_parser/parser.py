import pypdf
import logging

logger = logging.getLogger(__name__)

def parse_pdf(file_path_or_obj):
    """
    Extracts text from a PDF file using pypdf.
    Supports file path strings and file-like objects (e.g. Django's UploadedFile).
    """
    text = ""
    try:
        reader = pypdf.PdfReader(file_path_or_obj)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        logger.error(f"Error parsing PDF: {str(e)}")
    return text.strip()
