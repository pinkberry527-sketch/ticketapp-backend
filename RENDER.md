# Deploying this backend to Render

Create a **Python web service** from this repository and set its **Root Directory** to `backend`.

Use these commands:

- **Build:** `pip install -r requirements.txt && python manage.py collectstatic --no-input`
- **Start:** `python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- **Health check path:** `/health/`

Create a Render PostgreSQL database and set `DATABASE_URL` on the web service from the database's **Internal Database URL**. Set these additional environment variables in the Render dashboard:

| Variable | Value |
| --- | --- |
| `SECRET_KEY` | A new, private Django secret key |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | The web service hostname, without `https://` |
| `CORS_ALLOWED_ORIGINS` | The deployed frontend origin, including `https://` |

If the admin uses a cross origin browser session, also set `CSRF_TRUSTED_ORIGINS` to the trusted frontend origin(s), including `https://`. For multiple origins, separate values with commas.

Render provides `PORT` and `RENDER_EXTERNAL_HOSTNAME` automatically. The settings use the database URL on Render and retain the existing individual `DB_*` variables for local development. Do not upload `.env` or put production secrets in this file.

Static files are collected during the build and served by WhiteNoise. The start command applies database migrations before launching Gunicorn.
