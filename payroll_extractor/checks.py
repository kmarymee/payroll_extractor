import re
from refine_data import refine_totals
from organize_data import organize_data

# Things that legitimately show up in the totals sections but that we don't extract.
BENIGN = [
    r'\w*\s?Earnings', r'Person\(s\)', r'Transaction\(s\)', r'CheckAmt', r'DirDep', r'NetPay',
    r'EMPLOYER LIABILITY', r'TAX LIABILITY', r'PFMLERPU', r'Payactiv', r'CS:\s*\w*', r'TOTAL',
]

# Every label the extractor knows how to read
KNOWN_LABELS = set()
for _items in organize_data([]).values():
    KNOWN_LABELS.update(_items)
KNOWN_LABELS.update({'401kPCT', '401kDLR', 'Medicare', 'Social Security', 'WA ER PFL', '401k', 'Rth 401 k'})
_KNOWN_BY_LENGTH = sorted(KNOWN_LABELS, key=len, reverse=True)

TOLERANCE_PER_DEPT = 0.011  # Employee/employer halves are rounded per person, so allow a cent or so per department


def find_unrecognized(section_name, refined_lines):
    """Lines that carry a dollar amount next to wording we don't know about (a renamed or brand new item)."""
    section_text = re.sub(r'^\d+|TOTALS$', '', section_name)
    found = []
    for line in refined_lines:
        if not re.search(r'\d\.\d{2}\b', line):
            continue
        text = line
        for label in _KNOWN_BY_LENGTH:
            text = text.replace(label, ' ')
        text = re.sub(r'[-\d.,*]+', ' ', text)
        for pattern in BENIGN:
            text = re.sub(pattern, ' ', text)
        leftover = re.sub(r'\s+', '', text)
        if leftover and leftover not in section_text:   # department names also show up on the NetPay lines
            found.append((leftover, line))
    return found


def _num(value):
    try:
        return float(str(value).replace('*', ''))
    except (TypeError, ValueError):
        return None


def reconcile(department_data, company_lines):
    """Compare the sum of the department columns to the COMPANY TOTALS section.
    Returns a list of human-readable problems (empty if everything lines up)."""
    problems = []
    company = organize_data(refine_totals(company_lines))
    for category, items in company.items():
        for label, company_value in items.items():
            if label == 'SUM':
                continue
            expected = _num(company_value)
            dept_values = [_num(d[category][label]) for d in department_data.values()]
            unreadable = [d for d, v in zip(department_data, dept_values)
                          if v is None and department_data[d][category][label] is not None]
            if unreadable:
                problems.append(f"{label}: could not read a number for department(s) {', '.join(unreadable)}")
                continue
            actual = sum(v for v in dept_values if v is not None)
            if expected is None:
                if actual:
                    problems.append(f"{label}: departments add up to {actual:.2f} but the company totals have no such line")
                continue
            if abs(actual - expected) > TOLERANCE_PER_DEPT * len(department_data):
                problems.append(f"{label}: departments add up to {actual:.2f} but company total says {expected:.2f}")
    return problems
