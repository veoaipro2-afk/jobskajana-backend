def priority(score: int) -> str:
    if score > 80:
        return "high"
    elif score > 60:
        return "medium"
    return "low"


def calculate_priority(title: str, description: str, location: str) -> int:
    score = 50
    
    text = (title + " " + description).lower()
    
    urgent_keywords = ["urgent", "immediate", "walk-in", "interview today"]
    for keyword in urgent_keywords:
        if keyword in text:
            score += 20
    
    if "remote" in location.lower() or "wfh" in location.lower():
        score += 10
    
    high_pay_keywords = ["50,000", "60,000", "70,000", "80,000", "1 lakh", "lpa"]
    for keyword in high_pay_keywords:
        if keyword in text:
            score += 15
    
    return min(score, 100)