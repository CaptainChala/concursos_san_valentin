import os

from django.contrib.auth import get_user_model

User = get_user_model()


def run():
    """Crea el administrador del sorteo con los datos de las variables de entorno.

    Se ejecuta solo al terminar `manage.py migrate` (ver apps.py) y es idempotente.
    Variables: ADMIN_USERNAME, ADMIN_EMAIL y ADMIN_PASSWORD (las tres son obligatorias).
    """
    username = os.getenv("ADMIN_USERNAME")
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")

    if not (username and email and password):
        print("Faltan ADMIN_USERNAME, ADMIN_EMAIL o ADMIN_PASSWORD en el entorno.")
        return

    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            is_admin=True,
            is_staff=True,
            is_superuser=True,
        )
        print(f"Admin creado: {username}")
    else:
        print(f"Admin ya existe: {username}")
