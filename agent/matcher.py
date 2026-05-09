RESUME_A_KEYWORDS = ["loan", "bank", "branch", "credit", "npa", "financial", "banking", "fintech", "lending", " teller", "account"]
RESUME_B_KEYWORDS = ["testing", "selenium", "api", "qa", "quality", "automation", "tester", "manual testing"]


def match_resume(description: str) -> str:
    text = description.lower()

    score_a = sum(1 for word in RESUME_A_KEYWORDS if word in text)
    score_b = sum(1 for word in RESUME_B_KEYWORDS if word in text)

    if score_a > score_b:
        return "A"
    elif score_b > score_a:
        return "B"
    return "A"