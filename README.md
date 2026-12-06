# Villa 360 🏔️

Plataforma de turismo para **Villa de Allende, Estado de México**, construida con Django.
Diseño en tonos **negro y beige**, con panel de administración personalizado.

## Secciones

- **Inicio** — hero, atractivos destacados, artesanías y agenda cultural.
- **Atractivos** — catálogo filtrable por categoría (naturaleza, balnearios, cultura, aventura, gastronomía) con página de detalle.
- **Artesanías** — directorio de artesanías locales con búsqueda y precios de referencia.
- **Eventos** — calendario de ferias y tradiciones del municipio.
- **Contacto** — formulario que guarda mensajes en la base de datos (visibles en el admin).
- **Panel de administración** (`/admin/`) — gestión completa de atractivos, artesanías, eventos y mensajes, con tema acorde al sitio.

## Requisitos

- Python 3.11+

## Puesta en marcha (local)

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo                 # datos de ejemplo (opcional)
python manage.py createsuperuser           # acceso al panel
python manage.py runserver
```

Abre http://127.0.0.1:8000 y el admin en http://127.0.0.1:8000/admin/.

## Despliegue en Render

El repo incluye un **Blueprint** (`render.yaml`) que crea el servicio web y una base de datos PostgreSQL gratis.

1. Entra a [dashboard.render.com](https://dashboard.render.com) → **New → Blueprint**.
2. Conecta tu cuenta de GitHub y selecciona el repo `villa360_jorje_santi`.
3. Render detecta `render.yaml` y creará:
   - Servicio web Python: `build.sh` + `gunicorn config.wsgi:application`
   - Base de datos PostgreSQL `villa360-db`
   - Variables `SECRET_KEY` (generada), `DEBUG=False`, `ALLOWED_HOSTS`, `DATABASE_URL`
4. (Opcional) Antes del primer deploy, agrega en el servicio las variables:
   - `DJANGO_SUPERUSER_USERNAME` / `DJANGO_SUPERUSER_EMAIL` / `DJANGO_SUPERUSER_PASSWORD`
   para que el admin se cree automáticamente en el build.
5. Da clic en **Apply** y espera el build. ¡Listo!

La configuración es 100 % por variables de entorno: local usa SQLite sin tocar nada; en producción Render inyecta `DATABASE_URL` y se usa PostgreSQL.

## Estructura

```
config/        Configuración por entorno (settings, urls)
core/          App principal: modelos, vistas, formularios, comando seed_demo
templates/     Plantillas del sitio + override del admin
static/css/    Hoja de estilos con el tema negro/beige
media/         Imágenes subidas desde el admin
render.yaml    Blueprint de despliegue en Render
build.sh       Build de Render (dependencias, estáticos, migraciones, seed)
```

## Notas de producción

- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` y `DATABASE_URL` se leen de variables de entorno.
- Los estáticos se sirven con WhiteNoise (`collectstatic` corre en el build).
- Para persistir imágenes subidas al admin en Render, considera un disco persistente o un storage externo (S3/Cloudinary), ya que el filesystem del plan free es efímero.
