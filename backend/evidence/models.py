import hashlib
from django.db import models

class Evidence(models.Model):
    case = models.ForeignKey("cases.Case", on_delete=models.CASCADE, related_name="evidences")
    file = models.FileField(upload_to="evidence/")
    sha256_hash = models.CharField(max_length=64, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.file and not self.sha256_hash:
            hasher = hashlib.sha256()
            # Check if self.file supports chunking (standard for Django UploadedFile)
            if hasattr(self.file, 'chunks'):
                for chunk in self.file.chunks():
                    hasher.update(chunk)
            else:
                # Fallback for simple file objects
                self.file.seek(0)
                hasher.update(self.file.read())
            self.sha256_hash = hasher.hexdigest()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Evidence #{self.id} for Case #{self.case.id} (Hash: {self.sha256_hash[:8]}...)"
