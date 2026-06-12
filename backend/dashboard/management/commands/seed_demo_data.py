from django.core.management.base import BaseCommand
from dashboard.models import PoliceUnit
from accounts.models import User
from django.db import transaction

class Command(BaseCommand):
    help = 'Seeds database with demo units and demo police users for Sahara'

    def handle(self, *args, **options):
        self.stdout.write("Seeding Sahara demo data...")
        
        with transaction.atomic():
            # 1. Create Police Units
            units_data = [
                {
                    "name": "Cyber Bureau",
                    "description": "Handles cybersecurity threats, cyberbullying, scams, hacking, and online harassment."
                },
                {
                    "name": "Women and Children Service Directorate",
                    "description": "Focuses on safety, abuse, domestic violence, and support services for women and children."
                },
                {
                    "name": "Human Trafficking Bureau",
                    "description": "Dedicated to combating human trafficking, forced labor, and exploitation."
                },
                {
                    "name": "Local Police Station",
                    "description": "Manages general local incidents, theft, assault, disturbances, and immediate response."
                }
            ]
            
            units = {}
            for unit_info in units_data:
                unit, created = PoliceUnit.objects.get_or_create(
                    name=unit_info["name"],
                    defaults={"description": unit_info["description"]}
                )
                units[unit.name] = unit
                if created:
                    self.stdout.write(f"Created PoliceUnit: {unit.name}")
                else:
                    self.stdout.write(f"PoliceUnit already exists: {unit.name}")
            
            # 2. Create Demo Users
            users_data = [
                {
                    "username": "system_admin",
                    "email": "sysadmin@sahara.gov",
                    "role": "SYSTEM_ADMIN",
                    "unit": None,
                    "is_staff": True,
                    "is_superuser": True
                },
                {
                    "username": "cyber_supervisor",
                    "email": "cybersup@sahara.gov",
                    "role": "SUPERVISOR",
                    "unit": units["Cyber Bureau"],
                    "is_staff": False
                },
                {
                    "username": "cyber_officer",
                    "email": "cyberoff@sahara.gov",
                    "role": "OFFICER",
                    "unit": units["Cyber Bureau"],
                    "is_staff": False
                },
                {
                    "username": "women_supervisor",
                    "email": "womensup@sahara.gov",
                    "role": "SUPERVISOR",
                    "unit": units["Women and Children Service Directorate"],
                    "is_staff": False
                },
                {
                    "username": "women_officer",
                    "email": "womenoff@sahara.gov",
                    "role": "OFFICER",
                    "unit": units["Women and Children Service Directorate"],
                    "is_staff": False
                }
            ]
            
            for u_info in users_data:
                user, created = User.objects.get_or_create(
                    username=u_info["username"],
                    defaults={
                        "email": u_info["email"],
                        "role": u_info["role"],
                        "police_unit": u_info["unit"],
                        "is_staff": u_info.get("is_staff", False),
                        "is_superuser": u_info.get("is_superuser", False)
                    }
                )
                if created:
                    user.set_password("password123")
                    user.save()
                    self.stdout.write(f"Created User: {user.username} (Role: {user.role}, Password: password123)")
                else:
                    # Update password anyway to ensure it is reset to password123
                    user.set_password("password123")
                    user.save()
                    self.stdout.write(f"Updated User password for: {user.username}")
                    
        self.stdout.write(self.style.SUCCESS("Demo database seeding completed successfully!"))
