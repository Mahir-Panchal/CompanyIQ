"""Read company names from uploaded CSV and Excel files."""
from io import BytesIO
import pandas as pd


def extract_company_names(uploaded_file, max_companies=50):
    """Extract a de-duplicated list of company names from CSV/XLSX."""
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()

    if name.endswith(".csv"):
        frame = pd.read_csv(BytesIO(raw))
    elif name.endswith((".xlsx", ".xls")):
        frame = pd.read_excel(BytesIO(raw))
    else:
        raise ValueError("Upload a CSV or Excel (.xlsx/.xls) file.")

    if frame.empty or len(frame.columns) == 0:
        raise ValueError("The uploaded file does not contain any data.")

    # Prefer a clearly named company column; otherwise use the first column.
    candidates = [
        column for column in frame.columns
        if str(column).strip().lower() in {
            "company", "company name", "company_name", "name"
        }
    ]
    column = candidates[0] if candidates else frame.columns[0]

    names, seen = [], set()
    for value in frame[column].dropna().tolist():
        company = " ".join(str(value).strip().split())
        key = company.casefold()
        if company and key not in seen:
            seen.add(key)
            names.append(company)

    if not names:
        raise ValueError("No company names were found in the selected column.")
    if len(names) > max_companies:
        raise ValueError(
            f"Found {len(names)} companies. The current limit is {max_companies}."
        )
    return names
