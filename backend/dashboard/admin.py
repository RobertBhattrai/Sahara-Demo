from django.contrib import admin
from .models import PoliceUnit

@admin.register(PoliceUnit)
class PoliceUnitAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
