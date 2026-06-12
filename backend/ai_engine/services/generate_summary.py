def generate_summary(description):
    words = description.split()
    summary_words = words[:15]
    summary_text = " ".join(summary_words)
    if len(words) > 15:
        summary_text += "..."
    return f"AI Summary: Citizen reported an incident matching the pattern. Key details: '{summary_text}'"
