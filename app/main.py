from fastapi import FastAPI, UploadFile, File
from app.ocr import process_pdf
import tempfile
import os
from app.extractor import extract_vendor_name

app = FastAPI()
 
@app.post("/upload")
def upload_file(file: UploadFile = File(...)):
    try:
        # create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            # write uploaded file content into temp file
            temp_file.write(file.file.read())
            temp_path = temp_file.name

        # process PDF using OCR pipeline
        result = process_pdf(temp_path)

        # delete temp file after processing
        os.remove(temp_path)

        return {
            "status": "success",
            "data": result
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
    
def extract_vendor_name(lines):
    """
    Extracts vendor name using heuristic rules.

    Args:
        lines (List[str]): OCR lines

    Returns:
        str: detected vendor name or None
    """
    try:
        # consider only top 5 lines
        top_lines = lines[:5]

        # keywords to ignore
        keywords = ["invoice", "date", "total", "gst", "bill"]

        best_line = None
        best_score = 0

        for line in top_lines:
            line_lower = line.lower()

            # skip lines with unwanted keywords
            if any(keyword in line_lower for keyword in keywords):
                continue

            # count alphabets and digits
            alpha_count = sum(c.isalpha() for c in line)
            digit_count = sum(c.isdigit() for c in line)

            # simple scoring: more alphabets, fewer digits
            score = alpha_count - digit_count

            if score > best_score:
                best_score = score
                best_line = line

        return best_line

    except Exception as e:
        raise Exception(f"Error extracting vendor name: {str(e)}")