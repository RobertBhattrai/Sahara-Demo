def suggest_authority(category):
    cat_lower = category.lower()
    if "cyber" in cat_lower:
        return "Cyber Bureau"
    elif "trafficking" in cat_lower or "abuse" in cat_lower:
        return "Human Trafficking Bureau"
    elif "woman" in cat_lower or "women" in cat_lower:
        return "Women and Children Service Directorate"
    else:
        return "Local Police Station"
