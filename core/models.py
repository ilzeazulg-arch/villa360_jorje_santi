from django.contrib.auth.models import User
from django.db import models


class Atractivo(models.Model):
    """Atractivo turístico de Villa de Allende (balnearios, bosques, miradores, etc.)."""

    CATEGORIAS = [
        ("naturaleza", "Naturaleza y bosques"),
        ("balneario", "Balnearios y aguas termales"),
        ("cultura", "Cultura e historia"),
        ("aventura", "Aventura y deporte extremo"),
        ("gastronomia", "Gastronomía"),
    ]

    nombre = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    categoria = models.CharField(max_length=20, choices=CATEGORIAS, default="naturaleza")
    descripcion = models.TextField()
    imagen = models.ImageField(upload_to="atractivos/", blank=True, null=True)
    como_llegar = models.TextField(blank=True)
    destacado = models.BooleanField(default=False, help_text="Aparece en la portada")
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Atractivo turístico"
        verbose_name_plural = "Atractivos turísticos"
        ordering = ["-destacado", "nombre"]

    def __str__(self):
        return self.nombre

    @property
    def inicial(self):
        return self.nombre.strip()[:1].upper()


class Artesania(models.Model):
    """Artesanía o producto artesanal típico del municipio."""

    nombre = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    artesano = models.CharField(max_length=120, blank=True)
    tecnica = models.CharField(max_length=120, blank=True)
    descripcion = models.TextField()
    precio_referencia = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True)
    imagen = models.ImageField(upload_to="artesanias/", blank=True, null=True)
    disponible = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Artesanía"
        verbose_name_plural = "Artesanías"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

    @property
    def inicial(self):
        return self.nombre.strip()[:1].upper()


class Evento(models.Model):
    """Feria, festival o tradición del calendario de Villa de Allende."""

    nombre = models.CharField(max_length=150)
    fecha = models.DateField()
    lugar = models.CharField(max_length=150, blank=True)
    descripcion = models.TextField()
    anual = models.BooleanField(default=True, help_text="Se celebra cada año")
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"
        ordering = ["fecha"]

    def __str__(self):
        return f"{self.nombre} ({self.fecha.year})"


class FotoGaleria(models.Model):
    """Fotografía de la galería: paisajes, fiestas, talleres y artesanías."""

    titulo = models.CharField(max_length=120)
    descripcion = models.CharField(max_length=200, blank=True)
    imagen = models.ImageField(upload_to="galeria/")
    orden = models.PositiveIntegerField(default=0, help_text="Menor número aparece primero")
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Foto de galería"
        verbose_name_plural = "Fotos de galería"
        ordering = ["orden", "-creado"]

    def __str__(self):
        return self.titulo


class Comentario(models.Model):
    """Comentario de un usuario registrado sobre un atractivo o una foto."""

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comentarios")
    texto = models.TextField(max_length=1000)
    atractivo = models.ForeignKey(Atractivo, null=True, blank=True, on_delete=models.CASCADE, related_name="comentarios")
    foto = models.ForeignKey(FotoGaleria, null=True, blank=True, on_delete=models.CASCADE, related_name="comentarios")
    respuesta_a = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.CASCADE, related_name="respuestas"
    )
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Comentario"
        verbose_name_plural = "Comentarios"
        ordering = ["-creado"]

    def __str__(self):
        destino = self.atractivo or self.foto or "?"
        return f"{self.usuario.username} en {destino}"


class Like(models.Model):
    """Me gusta de un usuario a un comentario."""

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
    comentario = models.ForeignKey(Comentario, on_delete=models.CASCADE, related_name="likes")
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Me gusta"
        verbose_name_plural = "Me gusta"
        unique_together = ("usuario", "comentario")

    def __str__(self):
        return f"{self.usuario.username} ♥ {self.comentario_id}"


class Notificacion(models.Model):
    """Aviso para un usuario: respuestas y me gusta en sus comentarios."""

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notificaciones")
    texto = models.CharField(max_length=200)
    url = models.CharField(max_length=300, blank=True)
    leida = models.BooleanField(default=False)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"
        ordering = ["-creado"]

    def __str__(self):
        return f"{self.usuario.username}: {self.texto}"


class MensajeContacto(models.Model):
    """Mensaje enviado desde el apartado de contacto."""

    nombre = models.CharField(max_length=120)
    email = models.EmailField()
    asunto = models.CharField(max_length=150)
    mensaje = models.TextField()
    leido = models.BooleanField(default=False)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mensaje de contacto"
        verbose_name_plural = "Mensajes de contacto"
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.nombre} — {self.asunto}"
