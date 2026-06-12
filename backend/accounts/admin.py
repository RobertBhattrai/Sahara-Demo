from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, AnonymousSession

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'police_unit', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Police Role Information', {'fields': ('role', 'police_unit')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Police Role Information', {'fields': ('role', 'police_unit')}),
    )

@admin.register(AnonymousSession)
class AnonymousSessionAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'pin', 'created_at')
    readonly_fields = ('session_id', 'pin', 'created_at')
