import os
import re

from django.conf import settings
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.utils.text import slugify
from PIL import Image, ImageDraw

from core.imagenes import dibujar_escena
from core.models import Atractivo, Artesania, Evento, FotoGaleria


def _asignar_imagen(obj, tipo, carpeta):
    """Genera la ilustración temática y la guarda si el registro aún no tiene imagen."""
    if obj.imagen:
        return
    os.makedirs(carpeta, exist_ok=True)
    nombre = f"{obj.slug}.jpg"
    ruta = os.path.join(carpeta, nombre)
    dibujar_escena(tipo).save(ruta, "JPEG", quality=88)
    with open(ruta, "rb") as fh:
        obj.imagen.save(nombre, ContentFile(fh.read()), save=True)
    os.remove(ruta)

# Fotos reales del repositorio que sustituyen a las ilustraciones generadas.
# Solo se aplican si el registro aún no tiene imagen o la imagen actual es
# una ilustración dibujada por este comando (nunca una foto subida por el admin).
FOTOS_REALES = {
    "bosque-de-oyameles": "atractivos/bosque-de-la-sierra_Rk42Nv.png",
    "parroquia-y-centro-historico": "atractivos/templo-con-jardin_Xd73Pq.png",
    "ceramica-de-alta-temperatura": "artesanias/ceramica-pintada-a-mano_Bt59Jd.png",
    "cesteria-de-pino-y-otate": "artesanias/cestas-tejidas-de-palma_Vg81Km.jpg",
    "joyeria-en-mostacilla": "artesanias/joyeria-en-mostacilla-mavel-alzate_9sH2Wt.jpg",
}


def _aplicar_foto_real(obj):
    """Apunta la imagen del registro a la foto real del repo, si existe."""
    ruta_relativa = FOTOS_REALES.get(obj.slug)
    if not ruta_relativa:
        return
    if not os.path.exists(os.path.join(settings.MEDIA_ROOT, ruta_relativa)):
        return
    if obj.imagen:
        nombre = os.path.basename(obj.imagen.name)
        generada = re.fullmatch(re.escape(obj.slug) + r"(_[A-Za-z0-9]{7})?\.jpg", nombre)
        if not generada:
            return
    obj.imagen.name = ruta_relativa
    obj.save(update_fields=["imagen"])


PALETA = {
    "fondo": "#ecdfc6",
    "tinta": "#241f17",
    "barro": "#b4643f",
    "crema": "#f6eddb",
}


def dibujar_patron(tipo, ancho=900, alto=650):
    img = Image.new("RGB", (ancho, alto), PALETA["fondo"])
    d = ImageDraw.Draw(img)
    tinta = PALETA["tinta"]
    barro = PALETA["barro"]
    crema = PALETA["crema"]

    if tipo == "zigzag":
        paso, alto_onda = 60, 40
        for i in range(-alto, alto * 2, paso):
            puntos = [(x, i + (alto_onda if (x // paso) % 2 else 0)) for x in range(0, ancho + paso, paso)]
            d.line(puntos, fill=tinta, width=14)
    elif tipo == "rombos":
        paso = 90
        for y in range(0, alto + paso, paso):
            for x in range(0, ancho + paso, paso):
                offset = paso // 2 if (y // paso) % 2 else 0
                cx, cy = x + offset, y
                d.polygon([(cx, cy - 40), (cx + 40, cy), (cx, cy + 40), (cx - 40, cy)], outline=tinta, width=10)
                d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=barro)
    elif tipo == "lineas":
        y = 0
        i = 0
        while y < alto:
            grosor = 26 if i % 3 else 46
            color = tinta if i % 2 else barro
            d.rectangle([0, y, ancho, y + grosor], fill=color)
            y += grosor + 30
            i += 1
    elif tipo == "puntos":
        for y in range(45, alto, 80):
            for x in range(45, ancho, 80):
                radio = 16 if (x // 80 + y // 80) % 2 else 26
                d.ellipse([x - radio, y - radio, x + radio, y + radio], fill=tinta)
    elif tipo == "espigas":
        paso = 120
        for x in range(0, ancho + paso, paso):
            d.line([(x, alto), (x, 0)], fill=barro, width=12)
            for y in range(40, alto, 90):
                d.line([(x, y), (x - 45, y - 45)], fill=tinta, width=8)
                d.line([(x, y), (x + 45, y - 45)], fill=tinta, width=8)
    else:
        for y in range(0, alto, 60):
            for x in range(0, ancho, 60):
                color = tinta if (x // 60 + y // 60) % 2 else crema
                d.rectangle([x + 6, y + 6, x + 54, y + 54], fill=color, outline=tinta, width=4)

    d.rectangle([0, 0, ancho - 1, alto - 1], outline=tinta, width=6)
    return img


class Command(BaseCommand):
    help = "Carga datos de ejemplo de Villa de Allende para probar la plataforma."

    def handle(self, *args, **options):
        atractivos = [
            {
                "nombre": "Bosque de Oyameles",
                "categoria": "naturaleza",
                "destacado": True,
                "descripcion": "Extensión de bosque de oyamel y pino ideal para caminata, ciclismo de montaña y camping. En temporada de lluvias el musgo cubre el suelo y el ambiente es de cuento.",
                "como_llegar": "Desde la cabecera municipal toma la carretera hacia Valle de Bravo y sigue las señalizaciones de los parajes ejidales.",
                "escena": "bosque",
            },
            {
                "nombre": "Balneario Agua Caliente",
                "categoria": "balneario",
                "destacado": True,
                "descripcion": "Aguas termales naturales con albercas rodeadas de vegetación. Perfecto para un fin de semana en familia con asadores y área de restaurantes.",
                "como_llegar": "A 15 minutos del centro de Villa de Allende por la carretera a San Agustín.",
                "escena": "balneario",
            },
            {
                "nombre": "Mirador de la Sierra",
                "categoria": "naturaleza",
                "destacado": True,
                "descripcion": "Punto panorámico desde donde se aprecia toda la cuenca y, en días despejados, la presa de Valle de Bravo. El atardecer es imperdible.",
                "como_llegar": "Camino de terracería apto para auto; el último tramo se hace a pie (10 minutos).",
                "escena": "mirador",
            },
            {
                "nombre": "Parapente en la Sierra",
                "categoria": "aventura",
                "destacado": False,
                "descripcion": "Zona de despegue reconocida para parapente con vistas espectaculares. Operadores locales ofrecen vuelos biplaza con instructores certificados.",
                "como_llegar": "Se accede con los operadores locales; pregunta en la plaza del pueblo.",
                "escena": "parapente",
            },
            {
                "nombre": "Parroquia y centro histórico",
                "categoria": "cultura",
                "destacado": False,
                "descripcion": "El corazón del pueblo: su parroquia, el jardín central y los portales donde se disfruta un café con pan de la región.",
                "como_llegar": "En el centro de la cabecera municipal.",
                "escena": "parroquia",
            },
            {
                "nombre": "Ruta del hongo y la trucha",
                "categoria": "gastronomia",
                "destacado": False,
                "descripcion": "En temporada de lluvias los restaurantes de la ruta de los bosques sirven hongos de temporada y trucha fresca de los criaderos locales.",
                "como_llegar": "Sobre el camino a los parajes del bosque, sigue los letreros de los restaurantes rústicos.",
                "escena": "gastronomia",
            },
        ]

        artesanias = [
            {
                "nombre": "Textiles de lana teñida natural",
                "artesano": "Taller familiar Mendoza",
                "tecnica": "Telar de cintura y tintes naturales",
                "descripcion": "Bufandas, sarapes y cojines tejidos en lana de oveja con tintes de cempasúchil, añil y cáscara de nuez.",
                "precio_referencia": 350,
                "escena": "textiles",
            },
            {
                "nombre": "Cestería de pino y otate",
                "artesano": "Don Rafael S.",
                "tecnica": "Tejido espiral",
                "descripcion": "Canastas, tortilleros y adornos tejidos con fibras del bosque, una tradición de varias generaciones.",
                "precio_referencia": 120,
                "escena": "cesteria",
            },
            {
                "nombre": "Talabartería artesanal",
                "artesano": "Curtiduría El Herradero",
                "tecnica": "Grabado y costura a mano",
                "descripcion": "Cintos, bolsas y huaraches de piel grabada con motivos de la sierra.",
                "precio_referencia": 480,
                "escena": "talabarteria",
            },
            {
                "nombre": "Cerámica de alta temperatura",
                "artesano": "Colectiva Manos de Barro",
                "tecnica": "Torneado y esmaltes",
                "descripcion": "Tazas, platos y macetas con diseños inspirados en la fauna del bosque.",
                "precio_referencia": 180,
                "escena": "ceramica",
            },
            {
                "nombre": "Joyería en mostacilla",
                "artesano": "Mavel Alzate Accesorios",
                "tecnica": "Tejido con mostacilla y chaquira",
                "descripcion": "Collares, aretes y pulseras con diseños de mariposas tejidos a mano, cuenta por cuenta.",
                "precio_referencia": 220,
            },
        ]

        eventos = [
            {
                "nombre": "Feria de la Candelaria",
                "fecha": "2030-02-02",
                "lugar": "Centro de Villa de Allende",
                "descripcion": "La festividad más importante del municipio: procesiones, música de viento, juegos mecánicos y la verbena popular en el jardín central.",
            },
            {
                "nombre": "Festival del Hongo",
                "fecha": "2030-08-15",
                "lugar": "Parajes del bosque",
                "descripcion": "Exposición gastronómica y educativa en torno a los hongos de temporada, con degustaciones y recorridos guiados por el bosque.",
            },
            {
                "nombre": "Fiesta de San Miguel Arcángel",
                "fecha": "2030-09-29",
                "lugar": "Parroquia central",
                "descripcion": "Celebración patronal con mañanitas, castillo, toritos y danzas tradicionales de las comunidades del municipio.",
            },
        ]

        carpeta_atractivos = os.path.join(settings.MEDIA_ROOT, "atractivos")
        for datos in atractivos:
            datos = dict(datos)
            escena = datos.pop("escena", None)
            obj, creado = Atractivo.objects.get_or_create(slug=slugify(datos["nombre"]), defaults=datos)
            if escena:
                _asignar_imagen(obj, escena, carpeta_atractivos)
            _aplicar_foto_real(obj)
            self.stdout.write(("+ " if creado else "= ") + obj.nombre)

        carpeta_artesanias = os.path.join(settings.MEDIA_ROOT, "artesanias")
        for datos in artesanias:
            datos = dict(datos)
            escena = datos.pop("escena", None)
            obj, creado = Artesania.objects.get_or_create(slug=slugify(datos["nombre"]), defaults=datos)
            if escena:
                _asignar_imagen(obj, escena, carpeta_artesanias)
            _aplicar_foto_real(obj)
            self.stdout.write(("+ " if creado else "= ") + obj.nombre)

        for datos in eventos:
            obj, creado = Evento.objects.get_or_create(nombre=datos["nombre"], defaults=datos)
            self.stdout.write(("+ " if creado else "= ") + obj.nombre)

        galeria = [
            ("Telar de cintura en el taller", "zigzag", "Textiles tejidos a mano con tintes naturales.", None),
            ("Rombos de la sierra", "rombos", "Motivo tradicional bordado en lana de oveja.", None),
            ("Franjas del sarape", "lineas", "Colores de la tierra en telar de pedales.", None),
            ("Puntos de bordado", "puntos", "Puntada de hilván aprendida de las abuelas.", None),
            ("Espigas de otate", "espigas", "Cestería fina con fibras del bosque.", None),
            ("Tablero de cestería", "canasta", "Trama y urdimbre en pino de la región.", None),
            ("Bordado geométrico y floral", None, "Hilos azules y negros con motivos de la sierra.",
             "galeria/bordado-geometrico-y-floral_Cn26Lw.png"),
            ("Estrellas de nieve en lana", None, "Tejido con estrellas de nieve en tonos de invierno.",
             "galeria/tejido-estrellas-de-nieve_Mf84Ts.png"),
        ]
        carpeta = os.path.join(settings.MEDIA_ROOT, "galeria")
        os.makedirs(carpeta, exist_ok=True)
        for orden, (titulo, tipo, descripcion, foto_real) in enumerate(galeria):
            foto, creado = FotoGaleria.objects.get_or_create(
                titulo=titulo,
                defaults={"descripcion": descripcion, "orden": orden},
            )
            if not foto.imagen and foto_real and os.path.exists(os.path.join(settings.MEDIA_ROOT, foto_real)):
                foto.imagen.name = foto_real
                foto.save(update_fields=["imagen"])
            elif not foto.imagen:
                nombre = f"{slugify(titulo)}.jpg"
                ruta = os.path.join(carpeta, nombre)
                dibujar_patron(tipo).save(ruta, "JPEG", quality=88)
                with open(ruta, "rb") as fh:
                    foto.imagen.save(nombre, ContentFile(fh.read()), save=True)
                os.remove(ruta)
            self.stdout.write(("+ " if creado else "= ") + f"galeria: {foto.titulo}")

        self.stdout.write(self.style.SUCCESS("Datos de ejemplo listos."))
