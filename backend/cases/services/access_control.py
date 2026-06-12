from django.db.models import QuerySet
from cases.models import Case

def get_cases_for_user(user) -> QuerySet:
    if not user.is_authenticated:
        return Case.objects.none()
        
    if user.is_superuser or user.role == "SYSTEM_ADMIN":
        return Case.objects.all()
        
    if user.role in ["SUPERVISOR", "UNIT_ADMIN"]:
        if user.police_unit:
            return Case.objects.filter(assigned_unit=user.police_unit)
        return Case.objects.none()
        
    if user.role == "OFFICER":
        return Case.objects.filter(assigned_officer=user)
        
    return Case.objects.none()


def can_view_case(user, case: Case) -> bool:
    if not user.is_authenticated:
        return False
        
    if user.is_superuser or user.role == "SYSTEM_ADMIN":
        return True
        
    if user.role in ["SUPERVISOR", "UNIT_ADMIN"]:
        return user.police_unit == case.assigned_unit
        
    if user.role == "OFFICER":
        return case.assigned_officer == user
        
    return False


def can_update_case(user, case: Case) -> bool:
    # Under-the-hood this might be identical to viewing, but can be customized later.
    return can_view_case(user, case)


def can_assign_case(user, case: Case) -> bool:
    if not user.is_authenticated:
        return False
        
    if user.is_superuser or user.role == "SYSTEM_ADMIN":
        return True
        
    if user.role in ["SUPERVISOR", "UNIT_ADMIN"]:
        return user.police_unit == case.assigned_unit
        
    return False
