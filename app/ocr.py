from pdf2image import convert_from_path  # library to convert PDF → images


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