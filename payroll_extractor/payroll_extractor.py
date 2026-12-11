import os
import sys
from assemble_document import assemble_document
from extract_data import ExtractionError

if __name__ == "__main__":
    args = sys.argv[1:]

    # If the path contained spaces and wasn't quoted, the shell splits it into several arguments.
    # Stitch it back together when that gives us a file that exists.
    if len(args) > 1 and os.path.isfile(" ".join(args)):
        args = [" ".join(args)]

    if len(args) != 1:
        for arg in sys.argv:
            print(f"Argument: {arg}")
        print("Invalid Arguments.")
        print("Usage: python payroll_extractor.py <pdf_path>")
        print("If the path contains spaces, wrap it in quotes.")
        sys.exit(1)

    pdf_path = args[0]
    try:
        assemble_document(pdf_path)
    except ExtractionError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    print("Done!")
    print(f"Payroll data extracted from {pdf_path} successfully!")
    sys.exit(0)
