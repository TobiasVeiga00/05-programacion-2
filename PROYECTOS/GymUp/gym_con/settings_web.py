"""
Configuración de GymUp para la versión publicada en internet.

Toma todo de settings.py y cambia solamente lo que hace falta para publicarlo.
"""
import os
import secrets
from pathlib import Path

from .settings import *  # noqa: F401,F403
from .settings import BASE_DIR, MIDDLEWARE

# Disco permanente del hosting: acá quedan la base de datos y la clave
DATOS = Path(os.environ.get('RAILWAY_VOLUME_MOUNT_PATH', BASE_DIR / 'datos_web'))
DATOS.mkdir(parents=True, exist_ok=True)

DEBUG = False
ALLOWED_HOSTS = ['.up.railway.app']


def leer_o_crear_clave():
    """La clave se genera la primera vez y queda guardada solo en el servidor."""
    archivo = DATOS / 'clave_web.txt'
    if not archivo.exists():
        archivo.touch(mode=0o600)
        archivo.write_text(secrets.token_urlsafe(60))
    return archivo.read_text()


SECRET_KEY = leer_o_crear_clave()

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': DATOS / 'db.sqlite3',
        'OPTIONS': {'timeout': 20},
    }
}

# El hosting recibe HTTPS y se lo avisa a Django con este encabezado
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# WhiteNoise sirve los estilos y scripts cuando DEBUG está desactivado
MIDDLEWARE = [
    MIDDLEWARE[0],
    'whitenoise.middleware.WhiteNoiseMiddleware',
    *MIDDLEWARE[1:],
]
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
