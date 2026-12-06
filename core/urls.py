from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("atractivos/", views.atractivos, name="atractivos"),
    path("atractivos/<slug:slug>/", views.detalle_atractivo, name="detalle_atractivo"),
    path("artesanias/", views.artesanias, name="artesanias"),
    path("galeria/", views.galeria, name="galeria"),
    path("galeria/<int:pk>/", views.galeria_detalle, name="galeria_detalle"),
    path("eventos/", views.eventos, name="eventos"),
    path("contacto/", views.contacto, name="contacto"),
    path("contacto/gracias/", views.contacto_ok, name="contacto_ok"),
    path("cuentas/registro/", views.registro, name="registro"),
    path("cuentas/login/", auth_views.LoginView.as_view(template_name="core/login.html"), name="login"),
    path("cuentas/salir/", auth_views.LogoutView.as_view(), name="logout"),
    path("cuenta/", views.cuenta, name="cuenta"),
    path("comentarios/<int:pk>/like/", views.like_comentario, name="like_comentario"),
    path("notificaciones/", views.notificaciones, name="notificaciones"),
]
