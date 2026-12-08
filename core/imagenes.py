"""Ilustraciones temáticas del sitio, dibujadas con Pillow.

Cada escena representa un atractivo o artesanía de Villa de Allende con el
mismo estilo plano y paleta de tierra del resto del sitio. El comando
`seed_demo` las genera y las asigna como imagen de cada registro.
"""

from PIL import Image, ImageDraw

PALETA = {
    "cielo": "#ead9b6",
    "fondo": "#ecdfc6",
    "crema": "#f6eddb",
    "tinta": "#241f17",
    "barro": "#b4643f",
    "verde": "#5f6f4a",
    "verde_oscuro": "#3f4a33",
    "agua": "#9aa98c",
    "arena": "#d8c39a",
}

ANCHO, ALTO = 900, 650


def _borde(d):
    d.rectangle([0, 0, ANCHO - 1, ALTO - 1], outline=PALETA["tinta"], width=6)


def _sol(d, cx, cy, r=52):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PALETA["barro"], outline=PALETA["tinta"], width=5)


def _pino(d, x, base, alto, ancho, color):
    d.polygon([(x, base - alto), (x + ancho, base), (x - ancho, base)], fill=color, outline=PALETA["tinta"])
    d.polygon([(x, base - alto * 1.45), (x + ancho * 0.8, base - alto * 0.45), (x - ancho * 0.8, base - alto * 0.45)],
              fill=color, outline=PALETA["tinta"])
    d.rectangle([x - 7, base, x + 7, base + 26], fill=PALETA["tinta"])


def _colinas(d, linea_base):
    d.polygon([(0, ALTO), (0, linea_base + 60), (220, linea_base - 30), (470, linea_base + 40),
               (ANCHO, linea_base - 10), (ANCHO, ALTO)], fill=PALETA["arena"], outline=PALETA["tinta"])


def _montanas(d, base):
    d.polygon([(0, base), (230, base - 260), (430, base)], fill=PALETA["verde_oscuro"], outline=PALETA["tinta"])
    d.polygon([(200, base), (470, base - 320), (730, base)], fill=PALETA["verde"], outline=PALETA["tinta"])
    d.polygon([(520, base), (740, base - 210), (900, base), (900, base)], fill=PALETA["verde_oscuro"],
              outline=PALETA["tinta"])
    d.polygon([(470, base - 320), (540, base - 200), (400, base - 200)], fill=PALETA["crema"],
              outline=PALETA["tinta"])


def _ondas(d, x0, x1, y, paso=46, color=PALETA["tinta"], grosor=6):
    puntos = []
    arriba = True
    for x in range(x0, x1 + paso, paso):
        puntos.append((x, y - (14 if arriba else -14)))
        arriba = not arriba
    d.line(puntos, fill=color, width=grosor)


def dibujar_escena(tipo, ancho=ANCHO, alto=ALTO):
    img = Image.new("RGB", (ancho, alto), PALETA["fondo"])
    d = ImageDraw.Draw(img)
    tinta, barro, crema = PALETA["tinta"], PALETA["barro"], PALETA["crema"]

    if tipo == "bosque":
        d.rectangle([0, 0, ancho, alto], fill=PALETA["cielo"])
        _sol(d, 730, 120)
        _colinas(d, 430)
        for i, (x, h, w, c) in enumerate([
            (120, 220, 78, PALETA["verde_oscuro"]), (270, 300, 96, PALETA["verde"]),
            (450, 250, 84, PALETA["verde_oscuro"]), (620, 320, 100, PALETA["verde"]),
            (790, 230, 76, PALETA["verde_oscuro"]),
        ]):
            _pino(d, x, 560, h, w, c)
        _ondas(d, 40, ancho - 40, 600)

    elif tipo == "balneario":
        d.rectangle([0, 0, ancho, alto], fill=PALETA["cielo"])
        _sol(d, 150, 110)
        d.rectangle([0, 400, ancho, alto], fill=PALETA["arena"], outline=tinta)
        d.ellipse([90, 330, ancho - 90, 620], fill=PALETA["agua"], outline=tinta, width=6)
        _ondas(d, 220, ancho - 220, 430, color=crema, grosor=8)
        _ondas(d, 300, ancho - 300, 520, color=crema, grosor=8)
        for i in range(3):
            x = 640 + i * 55
            d.arc([x, 200, x + 46, 300], start=270, end=90, fill=crema, width=9)
            d.arc([x, 150, x + 46, 250], start=270, end=90, fill=crema, width=9)

    elif tipo == "mirador":
        d.rectangle([0, 0, ancho, alto], fill=PALETA["cielo"])
        _sol(d, 690, 140, r=62)
        _montanas(d, 460)
        d.rectangle([0, 460, ancho, alto], fill=PALETA["arena"], outline=tinta)
        for x in range(90, ancho, 130):
            d.rectangle([x, 380, x + 16, 560], fill=tinta)
        d.rectangle([40, 370, ancho - 40, 392], fill=tinta)
        d.rectangle([40, 560, ancho - 40, 590], fill=barro, outline=tinta)

    elif tipo == "parapente":
        d.rectangle([0, 0, ancho, alto], fill=PALETA["cielo"])
        _sol(d, 160, 120)
        _montanas(d, 500)
        for cx, cy, escala in [(560, 190, 1.0), (740, 130, 0.7), (410, 300, 0.55)]:
            w, h = 170 * escala, 46 * escala
            d.polygon([(cx - w / 2, cy), (cx + w / 2, cy), (cx + w / 4, cy - h), (cx - w / 4, cy - h)],
                      fill=barro, outline=tinta)
            d.line([(cx, cy), (cx - 14 * escala, cy + 90 * escala)], fill=tinta, width=4)
            d.line([(cx, cy), (cx + 14 * escala, cy + 90 * escala)], fill=tinta, width=4)
            d.ellipse([cx - 16 * escala, cy + 76 * escala, cx + 16 * escala, cy + 108 * escala],
                      fill=PALETA["verde_oscuro"], outline=tinta)

    elif tipo == "parroquia":
        d.rectangle([0, 0, ancho, alto], fill=PALETA["cielo"])
        _sol(d, 760, 110, r=44)
        d.rectangle([0, 520, ancho, alto], fill=PALETA["arena"], outline=tinta)
        d.rectangle([250, 240, 650, 540], fill=crema, outline=tinta, width=5)
        d.polygon([(230, 240), (670, 240), (450, 140)], fill=barro, outline=tinta)
        d.rectangle([420, 60, 480, 150], fill=crema, outline=tinta, width=5)
        d.polygon([(405, 60), (495, 60), (450, 10)], fill=barro, outline=tinta)
        d.ellipse([428, 80, 472, 124], outline=tinta, width=5)
        d.line([450, 80, 450, 124], fill=tinta, width=4)
        d.line([428, 102, 472, 102], fill=tinta, width=4)
        for x in (300, 560):
            d.polygon([(x, 540), (x, 420), (x + 50, 380), (x + 100, 420), (x + 100, 540)], fill=barro, outline=tinta)
        d.ellipse([415, 330, 485, 400], fill=barro, outline=tinta, width=5)

    elif tipo == "gastronomia":
        d.rectangle([0, 0, ancho, alto], fill=PALETA["cielo"])
        d.rectangle([0, 430, ancho, alto], fill=PALETA["arena"], outline=tinta)
        d.ellipse([170, 250, 730, 610], fill=crema, outline=tinta, width=6)
        d.ellipse([240, 310, 660, 550], fill=PALETA["cielo"], outline=tinta, width=4)
        d.ellipse([310, 360, 590, 500], fill=barro, outline=tinta, width=5)
        d.polygon([(330, 430), (570, 430), (540, 470), (360, 470)], fill=PALETA["verde"], outline=tinta)
        for mx, my, r in [(300, 330, 34), (600, 330, 30), (450, 300, 38)]:
            d.ellipse([mx - r, my - r // 2, mx + r, my + r // 2], fill=PALETA["arena"], outline=tinta, width=5)
            d.rectangle([mx - 6, my, mx + 6, my + 26], fill=crema, outline=tinta)

    elif tipo == "textiles":
        d.rectangle([0, 0, ancho, alto], fill=crema)
        d.rectangle([60, 110, 840, 540], fill=PALETA["arena"], outline=tinta, width=6)
        for y in range(140, 520, 34):
            color = barro if (y // 34) % 2 else PALETA["verde_oscuro"]
            d.rectangle([80, y, 820, y + 17], fill=color)
        for x in range(120, 800, 90):
            d.line([(x, 110), (x, 540)], fill=tinta, width=5)
        d.line([(60, 320), (840, 320)], fill=crema, width=14)
        d.rectangle([60, 110, 840, 540], outline=tinta, width=6)

    elif tipo == "cesteria":
        d.rectangle([0, 0, ancho, alto], fill=crema)
        d.polygon([(300, 200), (600, 200), (660, 560), (240, 560)], fill=PALETA["arena"], outline=tinta, width=6)
        for y in range(230, 560, 40):
            d.arc([240, y - 40, 660, y + 60], start=0, end=180, fill=barro, width=9)
        for x in range(330, 620, 55):
            d.line([(x, 205), (x + (40 if x < 460 else -40), 555)], fill=PALETA["verde_oscuro"], width=8)
        d.arc([240, 170, 660, 260], start=180, end=360, fill=barro, width=12)

    elif tipo == "talabarteria":
        d.rectangle([0, 0, ancho, alto], fill=crema)
        d.rectangle([70, 230, 830, 420], fill=barro, outline=tinta, width=6)
        for x in range(110, 800, 76):
            d.ellipse([x, 260, x + 40, 300], outline=crema, width=5)
            d.ellipse([x + 14, 330, x + 54, 370], outline=crema, width=5)
        d.rectangle([70, 240, 830, 262], outline=crema, width=4)
        d.rectangle([70, 388, 830, 410], outline=crema, width=4)
        d.ellipse([360, 470, 540, 610], outline=tinta, width=8)
        d.ellipse([392, 500, 508, 580], outline=tinta, width=5)

    else:  # ceramica
        d.rectangle([0, 0, ancho, alto], fill=crema)
        d.rectangle([0, 480, ancho, alto], fill=PALETA["arena"], outline=tinta)
        for cx, cy, w, h in [(250, 400, 150, 200), (460, 340, 190, 280), (680, 420, 130, 170)]:
            d.ellipse([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], fill=barro, outline=tinta, width=6)
            d.rectangle([cx - w // 5, cy - h // 2 - 26, cx + w // 5, cy - h // 2 + 6], fill=barro, outline=tinta, width=5)
            d.arc([cx - w // 2, cy - h // 4, cx + w // 2, cy + h // 2], start=20, end=160, fill=crema, width=7)

    _borde(d)
    return img
