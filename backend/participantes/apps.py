from django.apps import AppConfig
from django.db.models.signals import post_migrate


def crear_admin_tras_migrar(sender, **kwargs):
    # Corre cuando las tablas ya existen (no en cada arranque, antes de migrar).
    from . import create_admin

    create_admin.run()


class ParticipantesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "participantes"

    def ready(self):
        post_migrate.connect(
            crear_admin_tras_migrar, sender=self, dispatch_uid="participantes.crear_admin"
        )
