from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ComentarioForm, ContactoForm, RegistroForm
from .models import Atractivo, Artesania, Comentario, Evento, FotoGaleria, Like, MensajeContacto, Notificacion


def _url_de_comentario(comentario):
    if comentario.atractivo_id:
        return reverse("core:detalle_atractivo", args=[comentario.atractivo.slug]) + f"#c-{comentario.pk}"
    if comentario.foto_id:
        return reverse("core:galeria_detalle", args=[comentario.foto.pk]) + f"#c-{comentario.pk}"
    return "/"


def _notificar(usuario, texto, url):
    if not Notificacion.objects.filter(usuario=usuario, texto=texto, url=url, leida=False).exists():
        Notificacion.objects.create(usuario=usuario, texto=texto, url=url)


def _guardar_comentario(request, form, atractivo=None, foto=None):
    comentario = form.save(commit=False)
    comentario.usuario = request.user
    respuesta_id = request.POST.get("respuesta_a")
    if respuesta_id:
        padre = get_object_or_404(Comentario, pk=respuesta_id)
        comentario.respuesta_a = padre
        comentario.atractivo = padre.atractivo
        comentario.foto = padre.foto
        if padre.usuario_id != request.user.id:
            _notificar(
                padre.usuario,
                f"{request.user.username} respondió a tu comentario",
                _url_de_comentario(comentario),
            )
    else:
        comentario.atractivo = atractivo
        comentario.foto = foto
    comentario.save()
    return comentario


def _likes_dados(request, comentarios):
    if not request.user.is_authenticated:
        return set()
    return set(
        Like.objects.filter(usuario=request.user, comentario__in=comentarios).values_list("comentario_id", flat=True)
    )


def inicio(request):
    atractivos = Atractivo.objects.filter(activo=True)
    contexto = {
        "destacados": atractivos.filter(destacado=True)[:3],
        "artesanias": Artesania.objects.filter(disponible=True)[:4],
        "eventos": Evento.objects.order_by("fecha")[:3],
        "galeria": FotoGaleria.objects.all()[:3],
        "total_atractivos": atractivos.count(),
    }
    return render(request, "core/inicio.html", contexto)


def atractivos(request):
    cat = request.GET.get("cat", "")
    qs = Atractivo.objects.filter(activo=True)
    if cat:
        qs = qs.filter(categoria=cat)
    return render(
        request,
        "core/atractivos.html",
        {"atractivos": qs, "cat_actual": cat, "categorias": Atractivo.CATEGORIAS},
    )


def detalle_atractivo(request, slug):
    atractivo = get_object_or_404(Atractivo, slug=slug, activo=True)
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("core:login")
        form = ComentarioForm(request.POST)
        if form.is_valid():
            _guardar_comentario(request, form, atractivo=atractivo)
            return redirect("core:detalle_atractivo", slug=slug)
    else:
        form = ComentarioForm()
    comentarios = atractivo.comentarios.filter(respuesta_a__isnull=True).select_related("usuario")
    relacionados = Atractivo.objects.filter(activo=True, categoria=atractivo.categoria).exclude(pk=atractivo.pk)[:3]
    return render(
        request,
        "core/detalle_atractivo.html",
        {
            "atractivo": atractivo,
            "relacionados": relacionados,
            "comentarios": comentarios,
            "total_comentarios": atractivo.comentarios.count(),
            "likes_dados": _likes_dados(request, atractivo.comentarios.all()),
            "form": form,
            "comentario_url": request.path,
        },
    )


def artesanias(request):
    qs = Artesania.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(nombre__icontains=q) | Q(tecnica__icontains=q))
    return render(request, "core/artesanias.html", {"artesanias": qs, "q": q})


def galeria(request):
    return render(request, "core/galeria.html", {"fotos": FotoGaleria.objects.all()})


def galeria_detalle(request, pk):
    foto = get_object_or_404(FotoGaleria, pk=pk)
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("core:login")
        form = ComentarioForm(request.POST)
        if form.is_valid():
            _guardar_comentario(request, form, foto=foto)
            return redirect("core:galeria_detalle", pk=pk)
    else:
        form = ComentarioForm()
    comentarios = foto.comentarios.filter(respuesta_a__isnull=True).select_related("usuario")
    otras = FotoGaleria.objects.exclude(pk=pk)[:4]
    return render(
        request,
        "core/galeria_detalle.html",
        {
            "foto": foto,
            "otras": otras,
            "comentarios": comentarios,
            "total_comentarios": foto.comentarios.count(),
            "likes_dados": _likes_dados(request, foto.comentarios.all()),
            "form": form,
            "comentario_url": request.path,
        },
    )


@login_required
def like_comentario(request, pk):
    comentario = get_object_or_404(Comentario, pk=pk)
    like, creado = Like.objects.get_or_create(usuario=request.user, comentario=comentario)
    if not creado:
        like.delete()
    else:
        _notificar(
            comentario.usuario,
            f"A {request.user.username} le gustó tu comentario",
            _url_de_comentario(comentario),
        )
    destino = request.POST.get("next") or request.META.get("HTTP_REFERER") or "/"
    return redirect(destino)


@login_required
def notificaciones(request):
    notifs = request.user.notificaciones.all()[:50]
    request.user.notificaciones.filter(leida=False).update(leida=True)
    return render(request, "core/notificaciones.html", {"notifs": notifs})


def eventos(request):
    return render(request, "core/eventos.html", {"eventos": Evento.objects.all()})


def contacto(request):
    if request.method == "POST":
        form = ContactoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("core:contacto_ok")
    else:
        form = ContactoForm()
    return render(request, "core/contacto.html", {"form": form})


def contacto_ok(request):
    return render(request, "core/contacto_exito.html")


def registro(request):
    if request.user.is_authenticated:
        return redirect("core:inicio")
    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("core:inicio")
    else:
        form = RegistroForm()
    return render(request, "core/registro.html", {"form": form})


@login_required
def cuenta(request):
    mensajes = MensajeContacto.objects.filter(email=request.user.email)
    return render(request, "core/cuenta.html", {"mensajes": mensajes})
