from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ComentarioForm, ContactoForm, RegistroForm
from .models import Atractivo, Artesania, Evento, FotoGaleria, MensajeContacto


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
            comentario = form.save(commit=False)
            comentario.usuario = request.user
            comentario.atractivo = atractivo
            comentario.save()
            return redirect("core:detalle_atractivo", slug=slug)
    else:
        form = ComentarioForm()
    comentarios = atractivo.comentarios.select_related("usuario")
    relacionados = Atractivo.objects.filter(activo=True, categoria=atractivo.categoria).exclude(pk=atractivo.pk)[:3]
    return render(
        request,
        "core/detalle_atractivo.html",
        {
            "atractivo": atractivo,
            "relacionados": relacionados,
            "comentarios": comentarios,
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
            comentario = form.save(commit=False)
            comentario.usuario = request.user
            comentario.foto = foto
            comentario.save()
            return redirect("core:galeria_detalle", pk=pk)
    else:
        form = ComentarioForm()
    comentarios = foto.comentarios.select_related("usuario")
    otras = FotoGaleria.objects.exclude(pk=pk)[:4]
    return render(
        request,
        "core/galeria_detalle.html",
        {
            "foto": foto,
            "otras": otras,
            "comentarios": comentarios,
            "form": form,
            "comentario_url": request.path,
        },
    )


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
