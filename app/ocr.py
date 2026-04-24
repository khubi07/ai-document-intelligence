from pdf2image import convert_from_path  # library to convert PDF → images
import pytesseract  # OCR engine
from app.extractor import  extract_fields

def pdf_to_images(pdf_path):
    """
    Converts a PDF file into a list of PIL images (one per page)

    Args:
        pdf_path (str): path to the input PDF

    Returns:
        List[PIL.Image]: list of images (one per page)

    Raises:
        Exception: if conversion fails
    """
    try:
        # convert PDF to images with good OCR quality
        images = convert_from_path(pdf_path, dpi=300)

        return images

    except Exception as e:
        # fail loudly → easier debugging + better API handling
        raise Exception(f"Error converting PDF to images: {str(e)}")
    
def image_to_text(image):
    """
    Converts an image into raw text using Tesseract OCR.

    Args:
        image (PIL.Image): input image

    Returns:
        str: extracted raw text

    Raises:
        Exception: if OCR fails or returns empty text
    """
    try:
        # perform OCR
        text = pytesseract.image_to_string(image)

        # validate output
        if text is None or text.strip() == "":
            raise Exception("OCR returned empty text")

        return text

    except Exception as e:
        raise Exception(f"Error during OCR processing: {str(e)}")

def text_to_lines(text):
    """
    Splits raw OCR text into clean lines.

    Args:
        text (str): raw OCR text

    Returns:
        List[str]: list of non-empty lines
    """
    try:
        # split by newline (OCR preserves line structure)
        lines = text.split("\n")

        # remove empty / whitespace-only lines
        clean_lines = [line.strip() for line in lines if line.strip() != ""]

        return clean_lines

    except Exception as e:
        raise Exception(f"Error converting text to lines: {str(e)}")
        
def process_pdf(pdf_path):
    images = pdf_to_images(pdf_path)
    

    all_text = []
    failed_pages = []

    for i, img in enumerate(images):
        try:
            text = image_to_text(img)
            all_text.append(text)
            #Instead of using accept, use exception. change tis later
        except:
            failed_pages.append(i+1)

    raw_text = "\n".join(all_text)
    lines = text_to_lines(raw_text)
    fields = extract_fields(lines)

    return {
        "raw_text": raw_text,
        "lines": lines,
        "failed_pages": failed_pages,
        "fields": fields
    }