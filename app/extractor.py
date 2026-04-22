import re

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


def extract_date(lines):
    """
    Extracts date from OCR lines using regex + heuristics.

    Args:
        lines (List[str])

    Returns:
        str or None
    """
    try:
        # consider top 15 lines
        top_lines = lines[:15]

        # date-related keywords
        keywords = ["date", "dated", "invoice date"]

        # regex patterns
        patterns = [
            r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}",   # 12/05/2024
            r"\d{4}[-/]\d{1,2}[-/]\d{1,2}"      # 2024-05-12
        ]

        # STEP 1: prioritize lines with keywords
        for line in top_lines:
            line_lower = line.lower()

            if any(k in line_lower for k in keywords):
                for pattern in patterns:
                    match = re.search(pattern, line)
                    if match:
                        return match.group()

        # STEP 2: fallback → search all top lines
        for line in top_lines:
            for pattern in patterns:
                match = re.search(pattern, line)
                if match:
                    return match.group()

        return None

    except Exception as e:
        raise Exception(f"Error extracting date: {str(e)}")