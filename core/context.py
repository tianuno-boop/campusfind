from django.conf import settings

from .models import Match


def site(request):
    ctx = {"CAMPUS_NAME": settings.CAMPUS_NAME, "DESK_NAME": settings.DESK_NAME, "alert_count": 0}
    if request.user.is_authenticated:
        ctx["alert_count"] = Match.objects.filter(lost__reporter=request.user, lost__status="open",
                                                  found__status="open").count()
    return ctx
