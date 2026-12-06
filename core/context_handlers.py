from django.conf import settings


def site_settings(request):
    return {
        "SITE_NAME": settings.SITE_NAME,
    }


def notificaciones_pendientes(request):
    if request.user.is_authenticated:
        return {"notificaciones_pendientes": request.user.notificaciones.filter(leida=False).count()}
    return {"notificaciones_pendientes": 0}
