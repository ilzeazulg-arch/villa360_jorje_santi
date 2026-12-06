from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("atractivos/", views.atractivos, name="atractivos"),
    path("atractivos/<slug:slug>/", views.detalle_atractivo, name="detalle_atractivo"),
    path("artesanias/", views.artesanias, name="artesanias"),
    path("galeria/", views.galeria, name="galeria"),
    path("eventos/", views.eventos, name="eventos"),
    path("contacto/", views.contacto, name="contacto"),
    path("contacto/gracias/", views.contacto_ok, name="contacto_ok"),
]
