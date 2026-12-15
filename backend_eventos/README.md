# API REST de Agenda de Eventos

Backend desarrollado con Django REST Framework para la Evaluación Sumativa N.º 4 de Programación Back End (TI3041). Implementa el contrato de la aplicación Next.js recibida, con autenticación JWT, CORS, CRUD de categorías y eventos, etiquetas, paginación, búsqueda, filtros y permisos por organizador.

## Requisitos

- Python 3.10 o superior.
- Node.js 20 o superior si se desea ejecutar el frontend y su diagnóstico.

## Instalación y ejecución

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

La API queda disponible en `http://127.0.0.1:8000/api/v1/`. El frontend debe usar:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api/v1
```

Se autorizan los orígenes `http://localhost:3000` y `http://127.0.0.1:3000`.

## Diagnóstico oficial

Desde la carpeta del frontend:

```bash
npm install
npm run verificar -- http://127.0.0.1:8000/api/v1
```

Resultado validado durante la preparación: **48/48 verificaciones aprobadas; 50/50 puntos del grupo A**.

## Rutas implementadas

- `POST /auth/register/`, `POST /auth/token/`, `POST /auth/token/refresh/`, `GET /auth/profile/`
- `GET/POST /categorias/`, `GET/PUT/PATCH/DELETE /categorias/{id}/`
- `GET/POST /etiquetas/`
- `GET/POST /eventos/`, `GET/PUT/PATCH/DELETE /eventos/{id}/`

Las respuestas de error se normalizan a JSON y las contraseñas se validan y almacenan mediante el sistema de usuarios de Django.
