import datetime

def analyze_incident(description: str) -> dict:
    desc_lower = description.lower()
    
    # 1. Category and Police Unit logic
    if any(kw in desc_lower for kw in ["photo", "blackmail", "online", "facebook", "instagram", "message"]):
        category = "Cyber Harassment"
        subcategory = "Digital Blackmail / Extortion"
        recommended_police_unit = "Cyber Bureau"
    elif any(kw in desc_lower for kw in ["husband", "wife", "beat", "violence", "home", "family"]):
        category = "Domestic Violence"
        subcategory = "Spousal Abuse / Domestic Dispute"
        recommended_police_unit = "Women and Children Service Directorate"
    elif any(kw in desc_lower for kw in ["job", "foreign", "passport", "trafficking", "agent"]):
        category = "Human Trafficking Risk"
        subcategory = "Unlawful Recruitment / Forced Labor"
        recommended_police_unit = "Human Trafficking Bureau"
    else:
        category = "General Safety Concern"
        subcategory = "Miscellaneous / Investigation Required"
        recommended_police_unit = "Local Police Station"
        
    # 2. Risk Level and Urgency Score logic
    critical_keywords = ["life", "die", "kill", "beat", "violence", "blackmail", "suicide", "weapon", "gun", "knife", "force", "kidnap", "traffic"]
    high_keywords = ["repeated", "harassment", "stalk", "extortion", "abuse", "threaten", "husband", "wife"]
    medium_keywords = ["suspicious", "fraud", "pressure", "scam", "money"]
    
    if any(kw in desc_lower for kw in critical_keywords):
        risk_level = "Critical"
        urgency_score = 95
    elif any(kw in desc_lower for kw in high_keywords):
        risk_level = "High"
        urgency_score = 80
    elif any(kw in desc_lower for kw in medium_keywords):
        risk_level = "Medium"
        urgency_score = 55
    else:
        risk_level = "Low"
        urgency_score = 25

    # 3. Incident Summary
    words = description.split()
    summary_text = " ".join(words[:15])
    if len(words) > 15:
        summary_text += "..."
    incident_summary = f"Incident details a potential {category.lower()} case. Summary: {summary_text}"

    # 4. Timeline
    now = datetime.datetime.utcnow().isoformat() + "Z"
    timeline = [
        {
            "event": "Report Generated",
            "timestamp": now,
            "description": "System registered anonymous description and generated preliminary analysis."
        }
    ]

    # 5. Rights Information
    rights_information = [
        "Right to remain anonymous throughout the preliminary phase.",
        "Right to file an official First Information Report (FIR).",
        "Right to receive protection under domestic safety guidelines."
    ]

    # 6. Safety Recommendations & Evidence Recommendations
    if category == "Cyber Harassment":
        safety_recommendations = [
            "Do not respond to demands or threats from the blackmailer.",
            "Take screenshots of all chats, profiles, and communications.",
            "Enable multi-factor authentication (MFA) on all social media accounts."
        ]
        evidence_recommendations = [
            "Screenshots of threat messages.",
            "Links to the perpetrator's profiles.",
            "Original media files if blackmail is involved."
        ]
    elif category == "Domestic Violence":
        safety_recommendations = [
            "Find a safe environment or a designated shelter if threat of physical violence is imminent.",
            "Establish a code word with trusted friends or neighbors.",
            "Avoid spaces with lock-less doors or access to potential weapons."
        ]
        evidence_recommendations = [
            "Photos of physical injuries (if any).",
            "Audio/video logs of verbal threats.",
            "Medical records of treatment if relevant."
        ]
    elif category == "Human Trafficking Risk":
        safety_recommendations = [
            "Do not hand over your physical passport or ID to the recruiting agent.",
            "Verify the credentials and registration of the foreign employment agency.",
            "Keep emergency contact details of local embassies saved."
        ]
        evidence_recommendations = [
            "Copy of the contract or offer letter.",
            "Screenshots of chats with the recruitment agent.",
            "Payment receipts for visa or process fees."
        ]
    else:
        safety_recommendations = [
            "Avoid sharing confidential personal details with strangers.",
            "File an official inquiry if suspicious activity persists.",
            "Notify local authorities immediately if you feel physically unsafe."
        ]
        evidence_recommendations = [
            "General logs of dates, times, and descriptions of incidents.",
            "Physical descriptions or license plates if applicable.",
            "CCTV footage or photos of the scene."
        ]

    return {
        "category": category,
        "subcategory": subcategory,
        "risk_level": risk_level,
        "urgency_score": urgency_score,
        "incident_summary": incident_summary,
        "timeline": timeline,
        "rights_information": rights_information,
        "safety_recommendations": safety_recommendations,
        "evidence_recommendations": evidence_recommendations,
        "recommended_police_unit": recommended_police_unit
    }
