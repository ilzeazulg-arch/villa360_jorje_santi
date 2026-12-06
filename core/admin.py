from django.contrib import admin

from .models import Atractivo, Artesania, Comentario, Evento, FotoGaleria, Like, MensajeContacto, Notificacion

admin.site.site_header = "Villa 360 · Panel de administración"
admin.site.site_title = "Villa 360"
admin.site.index_title = "Gestión de contenido turístico"


@admin.register(Atractivo)
class AtractivoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "destacado", "activo", "creado")
    list_filter = ("categoria", "destacado", "activo")
    list_editable = ("destacado", "activo")
    search_fields = ("nombre", "descripcion")
    prepopulated_fields = {"slug": ("nombre",)}


@admin.register(Artesania)
class ArtesaniaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "artesano", "tecnica", "precio_referencia", "disponible")
    list_filter = ("disponible",)
    search_fields = ("nombre", "artesano", "tecnica")
    prepopulated_fields = {"slug": ("nombre",)}


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "fecha", "lugar", "anual")
    list_filter = ("anual",)
    search_fields = ("nombre", "lugar")


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ("usuario", "resumen", "atractivo", "foto", "creado")
    search_fields = ("texto", "usuario__username")
    list_filter = ("creado",)

    @admin.display(description="Texto")
    def resumen(self, obj):
        return obj.texto[:60]


@admin.register(FotoGaleria)
class FotoGaleriaAdmin(admin.ModelAdmin):
    list_display = ("titulo", "orden", "creado")
    list_editable = ("orden",)
    search_fields = ("titulo", "descripcion")


@admin.register(MensajeContacto)
class MensajeContactoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "email", "asunto", "leido", "fecha")
    list_filter = ("leido",)
    search_fields = ("nombre", "email", "asunto")
    readonly_fields = ("nombre", "email", "asunto", "mensaje", "fecha")
    list_editable = ("leido",)

    def has_add_permission(self, request):
        return False


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("usuario", "comentario", "creado")
    search_fields = ("usuario__username",)


@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ("usuario", "texto", "leida", "creado")
    list_filter = ("leida",)
    search_fields = ("usuario__username", "texto")
