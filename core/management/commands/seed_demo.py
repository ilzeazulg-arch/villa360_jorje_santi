from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.models import Atractivo, Artesania, Evento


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
            },
            {
                "nombre": "Balneario Agua Caliente",
                "categoria": "balneario",
                "destacado": True,
                "descripcion": "Aguas termales naturales con albercas rodeadas de vegetación. Perfecto para un fin de semana en familia con asadores y área de restaurantes.",
                "como_llegar": "A 15 minutos del centro de Villa de Allende por la carretera a San Agustín.",
            },
            {
                "nombre": "Mirador de la Sierra",
                "categoria": "naturaleza",
                "destacado": True,
                "descripcion": "Punto panorámico desde donde se aprecia toda la cuenca y, en días despejados, la presa de Valle de Bravo. El atardecer es imperdible.",
                "como_llegar": "Camino de terracería apto para auto; el último tramo se hace a pie (10 minutos).",
            },
            {
                "nombre": "Parapente en la Sierra",
                "categoria": "aventura",
                "destacado": False,
                "descripcion": "Zona de despegue reconocida para parapente con vistas espectaculares. Operadores locales ofrecen vuelos biplaza con instructores certificados.",
                "como_llegar": "Se accede con los operadores locales; pregunta en la plaza del pueblo.",
            },
            {
                "nombre": "Parroquia y centro histórico",
                "categoria": "cultura",
                "destacado": False,
                "descripcion": "El corazón del pueblo: su parroquia, el jardín central y los portales donde se disfruta un café con pan de la región.",
                "como_llegar": "En el centro de la cabecera municipal.",
            },
            {
                "nombre": "Ruta del hongo y la trucha",
                "categoria": "gastronomia",
                "destacado": False,
                "descripcion": "En temporada de lluvias los restaurantes de la ruta de los bosques sirven hongos de temporada y trucha fresca de los criaderos locales.",
                "como_llegar": "Sobre el camino a los parajes del bosque, sigue los letreros de los restaurantes rústicos.",
            },
        ]

        artesanias = [
            {
                "nombre": "Textiles de lana teñida natural",
                "artesano": "Taller familiar Mendoza",
                "tecnica": "Telar de cintura y tintes naturales",
                "descripcion": "Bufandas, sarapes y cojines tejidos en lana de oveja con tintes de cempasúchil, añil y cáscara de nuez.",
                "precio_referencia": 350,
            },
            {
                "nombre": "Cestería de pino y otate",
                "artesano": "Don Rafael S.",
                "tecnica": "Tejido espiral",
                "descripcion": "Canastas, tortilleros y adornos tejidos con fibras del bosque, una tradición de varias generaciones.",
                "precio_referencia": 120,
            },
            {
                "nombre": "Talabartería artesanal",
                "artesano": "Curtiduría El Herradero",
                "tecnica": "Grabado y costura a mano",
                "descripcion": "Cintos, bolsas y huaraches de piel grabada con motivos de la sierra.",
                "precio_referencia": 480,
            },
            {
                "nombre": "Cerámica de alta temperatura",
                "artesano": "Colectiva Manos de Barro",
                "tecnica": "Torneado y esmaltes",
                "descripcion": "Tazas, platos y macetas con diseños inspirados en la fauna del bosque.",
                "precio_referencia": 180,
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

        for datos in atractivos:
            obj, creado = Atractivo.objects.get_or_create(slug=slugify(datos["nombre"]), defaults=datos)
            self.stdout.write(("+ " if creado else "= ") + obj.nombre)

        for datos in artesanias:
            obj, creado = Artesania.objects.get_or_create(slug=slugify(datos["nombre"]), defaults=datos)
            self.stdout.write(("+ " if creado else "= ") + obj.nombre)

        for datos in eventos:
            obj, creado = Evento.objects.get_or_create(nombre=datos["nombre"], defaults=datos)
            self.stdout.write(("+ " if creado else "= ") + obj.nombre)

        self.stdout.write(self.style.SUCCESS("Datos de ejemplo listos."))
