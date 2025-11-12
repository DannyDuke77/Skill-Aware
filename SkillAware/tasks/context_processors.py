from .models import Deliverable

def pending_deliverables_count(request):
    if request.user.is_authenticated:
        count = Deliverable.objects.filter(assigned_to__user=request.user.profile, is_done=False).count()
    else:
        count = 0
    return {'pending_deliverables_count': count}