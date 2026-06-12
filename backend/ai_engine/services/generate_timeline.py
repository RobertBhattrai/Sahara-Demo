import datetime

def generate_timeline(description):
    now = datetime.datetime.utcnow().isoformat() + "Z"
    return [
        {
            "event": "Incident Reported",
            "timestamp": now,
            "description": "The incident was submitted anonymously by the citizen."
        },
        {
            "event": "AI Classification",
            "timestamp": now,
            "description": "System automatically categorized threat level and recommended unit placement."
        }
    ]
