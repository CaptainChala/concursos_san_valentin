FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

COPY . .

ENV PYTHONUNBUFFERED=1

# Las variables (clave secreta, correo, etc.) llegan desde backend/.env con docker compose.
CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn concurso.wsgi:application --bind 0.0.0.0:8000"]
