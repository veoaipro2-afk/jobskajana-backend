def classify_job(title: str, description: str) -> str:
    text = (title + " " + description).lower()

    banking_keywords = ["loan", "bank", "credit", "npa", "financial", "banking", "fintech", "lending", "investment"]
    procurement_keywords = ["procurement", "vendor", "supply chain", "purchase", "sourcing", "contracts"]
    remote_keywords = ["remote", "work from home", "wfh", "hybrid", "work from anywhere"]

    for keyword in banking_keywords:
        if keyword in text:
            return "banking"

    for keyword in procurement_keywords:
        if keyword in text:
            return "procurement"

    for keyword in remote_keywords:
        if keyword in text:
            return "remote"

    return "other"