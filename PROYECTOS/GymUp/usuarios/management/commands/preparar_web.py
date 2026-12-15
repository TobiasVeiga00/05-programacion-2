"""
Comando que deja lista la base de datos de la versión publicada.

Uso:
    python manage.py preparar_web

- Si no hay socios, carga los datos de ejemplo.
- Si cambió la variable REINICIO_DEMO, borra socios y cuotas y vuelve a cargar
  los datos de ejemplo. Se aplica una sola vez por cada valor, así un reinicio
  del servidor no borra lo que se haya cargado.
- Si están definidas DJANGO_SUPERUSER_USERNAME y DJANGO_SUPERUSER_PASSWORD,
  crea ese usuario para el panel de Administración (si todavía no existe).
"""
import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from usuarios.models import Cuota, Socio


class Command(BaseCommand):
    help = 'Prepara los datos de la versión publicada de GymUp'

    def handle(self, *args, **options):
        marca = settings.DATOS / 'ultimo_reinicio.txt'
        pedido = os.environ.get('REINICIO_DEMO', '').strip()
        aplicado = marca.read_text().strip() if marca.exists() else ''

        if pedido and pedido != aplicado:
            with transaction.atomic():
                Cuota.objects.all().delete()
                Socio.objects.all().delete()
                call_command('cargar_demo')
            marca.write_text(pedido)
            self.stdout.write('Datos de la demo reiniciados.')
        elif not Socio.objects.exists():
            call_command('cargar_demo')

        usuario = os.environ.get('DJANGO_SUPERUSER_USERNAME', '').strip()
        clave = os.environ.get('DJANGO_SUPERUSER_PASSWORD', '')
        Usuario = get_user_model()
        if usuario and clave and not Usuario.objects.filter(username=usuario).exists():
            Usuario.objects.create_superuser(username=usuario, password=clave)
            self.stdout.write('Usuario de Administración creado.')
