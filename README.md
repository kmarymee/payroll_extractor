# PAYROLL EXTRACTOR
### A python-based PDF processing tool for extracting accounting data from specific .PDF files

## Prerequisites
1. Ensure python is installed on the system.
2. Install the required packages listed in requirements.txt
    - Navigate to the directory where requirements.txt exists
    - Use pip to install the packages
    ```
    pip install -r requirements.txt
    ```

## Drag-and-Drop Usage
- Drag and drop a compatible .PDF file on to run_payroll.bat
- File names and paths containing spaces are fine.
- The spreadsheet is saved to the current directory (normally the folder containing run_payroll.bat); the full path is printed when it finishes.
- Read the messages in the window before closing it. If you see a **WARNING** block, something in the PDF didn't line up with the company totals or wasn't recognized, and the spreadsheet needs a human look.

## Command Line Usage
- Navigate to the directory where payroll_extractor.py exists.
- Run the script in python and provide the file path to the .PDF file you wish to process
EG:
    ```bat
    python payroll_extractor.py documents\payroll\010126.pdf
    ```
- If the path contains spaces, wrap it in quotes.
- The script will then output the spreadsheet to the current directory.