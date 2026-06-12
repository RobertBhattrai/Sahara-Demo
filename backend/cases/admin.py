from django.contrib import admin
from .models import Case, OfficialReport, CaseNote

@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = (
        'id', 
        'title', 
        'status', 
        'category', 
        'risk_level', 
        'assigned_unit', 
        'assigned_officer', 
        'created_at'
    )
    list_filter = ('status', 'risk_level', 'category', 'assigned_unit')
    search_fields = ('title', 'description', 'ai_summary')
    readonly_fields = ('created_at',)


@admin.register(OfficialReport)
class OfficialReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'case', 'full_name', 'citizenship_number', 'phone_number', 'submitted_at')
    search_fields = ('full_name', 'citizenship_number', 'case__id')
    readonly_fields = ('submitted_at',)


@admin.register(CaseNote)
class CaseNoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'case', 'author', 'note', 'created_at')
    search_fields = ('note', 'author__username', 'case__id')
    readonly_fields = ('created_at',)
