import sys
import pprint
from extract_data import extract_sections
from refine_data import refine_totals
from organize_data import organize_data, print_data
from checks import find_unrecognized, reconcile


def get_departments(data):
    department_nums = []
    for department_name in data.keys():
        department_nums.append(department_name[:2])
    return department_nums

def get_labels(data, section):
    keys = list(data.keys())
    return list(data[keys[0]][section].keys())


def print_warnings(warnings):
    if not warnings:
        print("Checks passed: department columns add up to the company totals and no unrecognized items were found.")
        return
    print()
    print("!" * 70)
    print(f"WARNING: {len(warnings)} thing(s) need a human look before you trust this spreadsheet:")
    for w in warnings:
        print(f"  - {w}")
    print("!" * 70)
    print()


def assemble_data(pdf_path):
    print("Assembling organized data...")
    #Extract totals from the PDF
    raw_totals, company_lines = extract_sections(pdf_path)

    output = {}
    warnings = []

    # For each totals section, refine and organize the data
    for k,v in raw_totals.items():
        refined_data = refine_totals(v)
        data = organize_data(refined_data)
        output[k] = data

        for item, line in find_unrecognized(k, refined_data):
            warnings.append(f"{k}: unrecognized item '{item}' on line: {line}")

    # Cross-check the department columns against the COMPANY TOTALS section
    if company_lines is not None:
        warnings.extend(f"Totals check: {problem}" for problem in reconcile(output, company_lines))

    else:
        warnings.append("Totals check skipped: the COMPANY TOTALS section was not found in the PDF.")

    print_warnings(warnings)
    return output

# print(assemble_data('PPE 110925.pdf'))


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python assemble_data.py <pdf_path>")
        sys.exit(1)

    pdf_path = sys.argv[1]
    test = assemble_data(pdf_path)

    # print(get_departments(test))
    # print(get_labels(test, "WITHHOLDING"))
    # print(get_labels(test, "DEDUCTIONS"))
    # print(get_labels(test, "WAGES & SALARIES"))
    # print(get_labels(test, "LIABILITIES"))

    print(pprint.pformat(test))

    # # Print the assembled data
    # for section, data in test.items():
    #     print(f"Section: {section}")
    #     print_data(data)
    #     print()