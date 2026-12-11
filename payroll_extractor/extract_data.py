import re
import sys
import pdfplumber

REPATTERN = r'^(\d{2}[A-Z]+TOTALS)$'


class ExtractionError(Exception):
    """Raised when the PDF doesn't contain the totals sections we expect."""


# Parse the PDF and extract the department totals sections plus the COMPANY TOTALS section.
# Returns (departments, company_lines):
#   departments   - {section header: [lines]} for each department totals section
#   company_lines - the lines of the COMPANYTOTALS section, or None if it was never found
def extract_sections(pdf_path):
    print(f"Extracting data from {pdf_path}...")
    raw_totals = {}
    company_lines = None
    with pdfplumber.open(pdf_path) as pdf:
        write_totals = False
        for page in pdf.pages:
            lines = page.extract_text_lines()
            for line in lines:
                # Some PDFs render spaces between words and some don't (e.g. "10CARE TOTALS" vs "10CARETOTALS"),
                # so match headers against the text with all whitespace removed.
                compact = re.sub(r'\s+', '', line['text'])

                if company_lines is not None:
                    company_lines.append(line['text']) # Still inside the company totals section
                    continue

                if re.match(REPATTERN, compact): # This indicates the beginning of a totals section
                    write_totals = compact
                    raw_totals[write_totals] = []
                    continue
                elif write_totals and line['text'].startswith('****'): # This indicates the end of a totals section
                    write_totals = False
                    continue
                elif compact == 'COMPANYTOTALS': # This begins the final (company-wide) totals section
                    write_totals = False
                    company_lines = []
                    continue

                if write_totals:
                    raw_totals[write_totals].append(line['text']) # Store the line from this totals section

    if not raw_totals:
        raise ExtractionError(
            "No department totals sections (like '10CARE TOTALS') were found in this PDF. "
            "Is this the right kind of payroll journal, or has its layout changed?")
    if company_lines is None:
        print("WARNING: The COMPANY TOTALS section was not found, so the totals cannot be cross-checked.")

    return raw_totals, company_lines


# Same as extract_sections, but only returns the department totals sections
def extract_totals(pdf_path):
    return extract_sections(pdf_path)[0]

# Debugging code to run the script and print the extracted totals data
# Provide a second argument of "raw" to print the raw totals data without refining or organizing it
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_data.py <pdf_path> <raw?>")
        sys.exit(1)

    if len(sys.argv) > 2 and sys.argv[2].lower() == "raw":
        print("Extracting raw totals data...")
        pdf_path = sys.argv[1]
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                for line in page.extract_text_lines():
                    print(line['text'])

    else:
        pdf_path = sys.argv[1] 
        totals_data = extract_totals(pdf_path)
        for section, lines in totals_data.items():
            print(f"Section: {section}")
            for line in lines:
                print(f"  {line}")