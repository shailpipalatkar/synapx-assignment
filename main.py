import re
import json
from pathlib import Path

MANDATORY_FIELDS = [
    "policy_number",
    "policyholder_name",
    "date",
    "time",
    "location",
    "description",
    "claim_type",
    "estimated_damage"
]

def extract_fields(text):
    data = {}

    patterns = {
        "policy_number": r"Policy Number[:\-]?\s*(\w+)",
        "policyholder_name": r"Name of Insured[:\-]?\s*([A-Za-z ]+)",
        "date": r"Date of Loss[:\-]?\s*([\d/]+)",
        "time": r"Time[:\-]?\s*([\d:APMapm ]+)",
        "location": r"Location of Loss[:\-]?\s*(.+)",
        "description": r"Description of Accident[:\-]?\s*(.+)",
        "claim_type": r"Claim Type[:\-]?\s*(\w+)",
        "estimated_damage": r"Estimate Amount[:\-]?\s*([\d,]+)"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            data[key] = match.group(1).strip()

    return data

def find_missing_fields(data):
    return [field for field in MANDATORY_FIELDS if field not in data]

def route_claim(data, missing_fields):
    description = data.get("description", "").lower()
    est_damage = int(data.get("estimated_damage", "0").replace(",", "")) if data.get("estimated_damage") else None
    claim_type = data.get("claim_type", "").lower()

    if missing_fields:
        return "Manual Review", "Mandatory fields are missing."

    if est_damage is not None and est_damage < 25000:
        return "Fast-track", "Estimated damage is less than 25,000."

    if any(word in description for word in ["fraud", "staged", "inconsistent"]):
        return "Investigation Flag", "Suspicious keywords found in description."

    if claim_type == "injury":
        return "Specialist Queue", "Claim type is injury."

    return "Standard Processing", "No special conditions met."

def process_fnol(file_path):
    text = Path(file_path).read_text(encoding="utf-8", errors="ignore")

    extracted_fields = extract_fields(text)
    missing_fields = find_missing_fields(extracted_fields)
    route, reason = route_claim(extracted_fields, missing_fields)

    output = {
        "extractedFields": extracted_fields,
        "missingFields": missing_fields,
        "recommendedRoute": route,
        "reasoning": reason
    }

    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    file_path = input("Enter FNOL text file path: ")
    process_fnol(file_path)
