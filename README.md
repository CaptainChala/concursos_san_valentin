# Concursos San Valentín

Aplicación web para un concurso de San Valentín: las personas se registran, confirman su correo y entran al sorteo; un administrador ve a los participantes y sortea un ganador, que recibe un correo.

> Proyecto desarrollado como **prueba técnica**, con alcance acotado (ver [Limitaciones](#limitaciones)).

## Cómo funciona

```
Participante                         Backend (Django REST)                    Celery + Redis
    │  1. se registra (nombre, correo, teléfono)                                     │
    ├─────────────────────────────────▶ guarda al participante ──── encola ────────▶ envía el correo
    │                                                                               │  de verificación
    │  2. abre el enlace del correo  ──▶ valida el token (JWT) y marca "verificado" │
    │
Administrador
    │  3. inicia sesión ───────────────▶ /api/admin/login/
    │  4. ve los participantes ────────▶ /api/admin/participantes/
    └─ 5. sortea ─────────────────────▶ elige al azar entre los verificados y le envía un correo
```

## Tecnologías

| Capa | Stack |
|---|---|
| Backend | Python 3.13, Django 4.2, Django REST Framework, django-cors-headers, PyJWT |
| Tareas asíncronas | Celery 5 + Redis (envío de correos fuera de la petición) |
| Base de datos | SQLite |
| Frontend | Vue 3, Vue Router, Axios, Vite |
| Despliegue local | Docker y Docker Compose (backend, worker de Celery, Redis y frontend) |

## Estructura

```
backend/
  concurso/         configuración de Django y de Celery
  participantes/    modelos, API, tareas de correo y creación del administrador
Frontend/
  src/views/        registro, verificación de correo, login del admin, lista y sorteo
docker-compose.yml  levanta los cuatro servicios
```

## Puesta en marcha con Docker

Requiere Docker con Compose.

1. Crea el archivo de variables a partir del ejemplo y complétalo (clave secreta, datos SMTP y credenciales del administrador):

   ```bash
   cp backend/.env.example backend/.env
   ```

   Para enviar correos con Gmail hace falta una [contraseña de aplicación](https://support.google.com/mail/answer/185833). `backend/.env` no se sube al repositorio.

2. Construye y levanta todo:

   ```bash
   docker compose up --build
   ```

3. Abre:
   - Frontend: <http://localhost:3000>
   - API: <http://localhost:8000/api/>

Al iniciar, el backend aplica las migraciones y, si `ADMIN_USERNAME`, `ADMIN_EMAIL` y `ADMIN_PASSWORD` están definidas, crea el usuario administrador (una sola vez).

## Sin Docker

```bash
# Backend (Python 3.13)
cd backend
python -m venv .venv && source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # y exporta sus variables en tu shell
python manage.py migrate
python manage.py runserver                             # http://127.0.0.1:8000

# Worker de Celery (necesita Redis corriendo; ajusta CELERY_BROKER_URL si no se llama "redis")
celery -A concurso worker --loglevel=info

# Frontend (Node 20+)
cd Frontend
npm install
npm run dev                                            # http://localhost:5173
```

Si la API no está en `http://127.0.0.1:8000/api/`, copia `Frontend/.env.example` a `Frontend/.env` y cambia `VITE_API_URL`.

## Variables de entorno (backend)

| Variable | Para qué | Por defecto |
|---|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django y firma de los enlaces de verificación | obligatoria si `DJANGO_DEBUG` no es `True` |
| `DJANGO_DEBUG` | Modo desarrollo | `False` |
| `DJANGO_ALLOWED_HOSTS` | Hosts permitidos (separados por coma) | `localhost,127.0.0.1` |
| `FRONTEND_URL` | Base del enlace del correo y origen permitido por CORS | `http://localhost:3000` |
| `CORS_ALLOWED_ORIGINS` | Orígenes permitidos (separados por coma) | `FRONTEND_URL` y `http://localhost:5173` |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS` | Servidor SMTP | `smtp.gmail.com`, `587`, `True` |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Credenciales SMTP | — |
| `DEFAULT_FROM_EMAIL` | Remitente de los correos | `EMAIL_HOST_USER` |
| `CELERY_BROKER_URL` | Broker de Celery | `redis://redis:6379/0` |
| `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Administrador que se crea al migrar | — (si faltan, no se crea) |

## API

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/registro/` | Registra un participante (`nombre_completo`, `email`, `telefono`) y encola el correo de verificación |
| `GET` | `/api/verificar/?token=` | Verifica el correo con el token del enlace |
| `POST` | `/api/set-password/` | Recibe el token y una contraseña (ver Limitaciones) |
| `POST` | `/api/admin/login/` | Valida las credenciales del administrador |
| `GET` | `/api/admin/participantes/` | Lista los participantes |
| `POST` | `/api/admin/sorteo/` | Elige un ganador entre los verificados y le escribe |

## Tests

```bash
cd backend
CELERY_TASK_ALWAYS_EAGER=True python manage.py test    # Celery en el mismo proceso, sin Redis
```

Hay pruebas del registro de un participante y del rechazo de un correo duplicado.

## Limitaciones

Es una prueba técnica y quedaron cosas fuera de alcance. Si esto fuera a producción, lo primero sería:

- **Autenticación del panel de administración.** `/api/admin/login/` solo comprueba las credenciales: no emite sesión ni token, y los endpoints `/api/admin/participantes/` y `/api/admin/sorteo/` no exigen autenticación.
- **Crear contraseña.** `/api/set-password/` valida el token, pero no guarda la contraseña (el modelo `Participante` no tiene ese campo).
- Los enlaces de verificación no llevan fecha de expiración.
- Base SQLite y Celery sin reintentos configurados.
