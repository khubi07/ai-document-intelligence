import re


# -------------------------------
# Shared helper
# -------------------------------

def calculate_confidence(signals):
    return round(sum(signals), 2)


# -------------------------------
# Vendor Name Extractor
# -------------------------------

def extract_vendor_name(lines):
    try:
        top_lines = lines[:5]

        ignore_keywords = [
            "invoice",
            "date",
            "total",
            "gst",
            "bill"
        ]

        best_line = None
        best_score = -1
        best_idx = 99

        for idx, line in enumerate(top_lines):

            line_lower = line.lower()

            if any(k in line_lower for k in ignore_keywords):
                continue

            alpha_count = sum(c.isalpha() for c in line)
            digit_count = sum(c.isdigit() for c in line)

            score = alpha_count - digit_count

            if score > best_score:
                best_score = score
                best_line = line
                best_idx = idx


        if not best_line:
            return None


        signals = []

        # keyword filtering succeeded implicitly
        signals.append(0.35)

        if best_idx < 3:
            signals.append(0.30)

        if best_score > 5:
            signals.append(0.35)


        confidence = calculate_confidence(signals)

        return {
            "value": best_line,
            "confidence": confidence,
            "source_line": best_line
        }

    except Exception as e:
        raise Exception(
            f"Error extracting vendor name: {str(e)}"
        )


# -------------------------------
# Date Extractor
# -------------------------------

def extract_date(lines):
    try:
        top_lines = lines[:15]

        keywords = [
            "date",
            "dated",
            "invoice date"
        ]

        patterns = [
            r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}",
            r"\d{4}[-/]\d{1,2}[-/]\d{1,2}"
        ]

        for idx, line in enumerate(top_lines):

            line_lower = line.lower()

            keyword_found = any(
                k in line_lower for k in keywords
            )

            for pattern in patterns:

                match = re.search(pattern, line)

                if match:

                    signals = []

                    if keyword_found:
                        signals.append(0.45)

                    signals.append(0.35)

                    if idx < 5:
                        signals.append(0.20)

                    confidence = calculate_confidence(signals)

                    return {
                        "value": match.group(),
                        "confidence": confidence,
                        "source_line": line
                    }

        return None

    except Exception as e:
        raise Exception(
            f"Error extracting date: {str(e)}"
        )


# -------------------------------
# Invoice Number Extractor
# -------------------------------

def extract_invoice_number(lines):
    try:
        top_lines = lines[:15]

        keywords = [
            "invoice no",
            "invoice number",
            "bill no",
            "inv"
        ]

        # must contain at least one digit
        pattern = r"(?=.*\d)[A-Z0-9]+(?:[-/][A-Z0-9]+)*"

        for idx, line in enumerate(top_lines):

            line_lower = line.lower()

            if any(k in line_lower for k in keywords):

                # remove keyword labels first
                cleaned = line

                for k in keywords:
                    cleaned = re.sub(
                        k,
                        "",
                        cleaned,
                        flags=re.IGNORECASE
                    )

                match = re.search(
                    pattern,
                    cleaned.upper()
                )

                if match:

                    signals = [
                        0.45,  # keyword context
                        0.40   # regex identifier
                    ]

                    if idx < 5:
                        signals.append(0.15)

                    confidence = calculate_confidence(signals)

                    return {
                        "value": match.group(),
                        "confidence": confidence,
                        "source_line": line
                    }

        return None

    except Exception as e:
        raise Exception(
            f"Error extracting invoice number: {str(e)}"
        )


# -------------------------------
# Total Amount Extractor
# -------------------------------

def extract_total_amount(lines):
    try:
        bottom_lines = lines[-10:]

        keywords = [
            "total",
            "grand total",
            "amount due"
        ]

        pattern = r"[\₹$]?\d[\d,]*\.?\d*"


        for idx, line in enumerate(bottom_lines):

            line_lower = line.lower()

            if any(k in line_lower for k in keywords):

                matches = re.findall(
                    pattern,
                    line
                )

                if matches:

                    signals = [
                        0.45,  # keyword
                        0.35   # regex
                    ]

                    if idx >= len(bottom_lines)-3:
                        signals.append(0.20)

                    confidence = calculate_confidence(signals)

                    return {
                        "value": matches[-1],
                        "confidence": confidence,
                        "source_line": line
                    }


        # fallback
        for line in bottom_lines:

            matches = re.findall(
                pattern,
                line
            )

            if matches:
                return {
                    "value": matches[-1],
                    "confidence": 0.50,
                    "source_line": line
                }

        return None

    except Exception as e:
        raise Exception(
            f"Error extracting total amount: {str(e)}"
        )


# -------------------------------
# Orchestrator
# -------------------------------

def extract_fields(lines):
    try:
        return {
            "vendor_name": extract_vendor_name(lines),
            "date": extract_date(lines),
            "invoice_number": extract_invoice_number(lines),
            "total_amount": extract_total_amount(lines)
        }

    except Exception as e:
        raise Exception(
            f"Field extraction failed: {str(e)}"
        )