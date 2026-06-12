from django.contrib import admin
from .models import Evidence

@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ('id', 'case', 'file', 'sha256_hash', 'uploaded_at')
    readonly_fields = ('sha256_hash', 'uploaded_at')
