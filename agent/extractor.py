import re
from typing import Optional, Dict


def extract_email(text: str) -> Optional[str]:
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    match = re.search(pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    patterns = [
        r'\b\d{10}\b',
        r'\b\+91\d{10}\b',
        r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)
    return None


def extract_company(text: str) -> Optional[str]:
    patterns = [
        r'at\s+([A-Z][a-zA-Z\s]+)',
        r'company:\s*([A-Z][a-zA-Z\s]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def extract_contact_info(text: str) -> Dict[str, Optional[str]]:
    return {
        "email": extract_email(text),
        "phone": extract_phone(text),
        "company": extract_company(text)
    }