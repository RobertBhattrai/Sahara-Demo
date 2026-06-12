from django.db import models

class Case(models.Model):
    STATUS_CHOICES = (
        ("DRAFT", "Draft"),
        ("SUBMITTED", "Submitted"),
        ("UNDER_REVIEW", "Under Review"),
        ("IN_PROGRESS", "In Progress"),
        ("CLOSED", "Closed"),
    )

    anonymous_user = models.ForeignKey("accounts.AnonymousSession", on_delete=models.CASCADE, related_name="cases")
    assigned_unit = models.ForeignKey("dashboard.PoliceUnit", null=True, blank=True, on_delete=models.SET_NULL, related_name="cases")
    assigned_officer = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="cases")
    title = models.CharField(max_length=255, blank=True, default="")
    category = models.CharField(max_length=100)
    risk_level = models.CharField(max_length=20)
    urgency_score = models.IntegerField(default=0)
    description = models.TextField()
    ai_summary = models.TextField(blank=True, null=True)
    timeline = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="DRAFT")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Case #{self.id} - {self.title or self.category} ({self.status})"


class OfficialReport(models.Model):
    case = models.OneToOneField(Case, on_delete=models.CASCADE, related_name="official_report")
    full_name = models.CharField(max_length=255)
    citizenship_number = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=50)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"OfficialReport for Case #{self.case.id} - {self.full_name}"


class CaseNote(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name="notes")
    author = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="notes")
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Note by {self.author.username} on Case #{self.case.id}"
