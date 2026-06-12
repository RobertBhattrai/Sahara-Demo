from django.core.management.base import BaseCommand
from dashboard.models import PoliceUnit
from accounts.models import User
from django.db import transaction

class Command(BaseCommand):
    help = 'Seeds database with initial Police Units and Hierarchical Police Users'

    def handle(self, *args, **options):
        self.stdout.write("Seeding data...")
        
        with transaction.atomic():
            # 1. Create units
            units_data = [
                {
                    "name": "Cyber Bureau",
                    "description": "Handles cybersecurity threats, online scams, phishing, hacking, and digital harassment."
                },
                {
                    "name": "Women and Children Service Directorate",
                    "description": "Handles domestic violence, child abuse, harassment, and welfare cases for women and children."
                },
                {
                    "name": "Human Trafficking Bureau",
                    "description": "Investigates human trafficking, labor exploitation, and smuggling."
                },
                {
                    "name": "Local Police Station",
                    "description": "Handles local neighborhood crime, theft, burglary, and general response cases."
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
            
            # 2. Create users
            users_data = [
                # Cyber Bureau Users
                {
                    "username": "cyber_officer",
                    "email": "cyber_off@sahara.gov",
                    "role": "OFFICER",
                    "unit": units["Cyber Bureau"],
                    "is_staff": False
                },
                {
                    "username": "cyber_supervisor",
                    "email": "cyber_sup@sahara.gov",
                    "role": "SUPERVISOR",
                    "unit": units["Cyber Bureau"],
                    "is_staff": False
                },
                {
                    "username": "cyber_admin",
                    "email": "cyber_adm@sahara.gov",
                    "role": "UNIT_ADMIN",
                    "unit": units["Cyber Bureau"],
                    "is_staff": False
                },
                # Human Trafficking Users
                {
                    "username": "traffic_officer",
                    "email": "traffic_off@sahara.gov",
                    "role": "OFFICER",
                    "unit": units["Human Trafficking Bureau"],
                    "is_staff": False
                },
                # System Admin
                {
                    "username": "sys_admin",
                    "email": "sysadmin@sahara.gov",
                    "role": "SYSTEM_ADMIN",
                    "unit": None,
                    "is_staff": True,
                    "is_superuser": True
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
                    self.stdout.write(f"User already exists: {user.username}")
                    
        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
