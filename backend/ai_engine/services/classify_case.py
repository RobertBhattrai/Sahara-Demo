def classify_case(description):
    desc_lower = description.lower()
    
    if any(kw in desc_lower for kw in ["hack", "scam", "cyber", "online", "phishing", "fraud", "harassment", "email"]):
        category = "Cyber Harassment"
        risk_level = "High"
        urgency_score = 80
    elif any(kw in desc_lower for kw in ["kidnap", "traffic", "child", "abuse", "woman", "women", "assault"]):
        category = "Human Trafficking"
        risk_level = "Critical"
        urgency_score = 95
    elif any(kw in desc_lower for kw in ["theft", "robbery", "stole", "burglary", "thief"]):
        category = "Theft / Robbery"
        risk_level = "Medium"
        urgency_score = 60
    else:
        category = "General Incident"
        risk_level = "Low"
        urgency_score = 30
        
    return {
        "category": category,
        "risk_level": risk_level,
        "urgency_score": urgency_score
    }
