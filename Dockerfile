# FinPact web app image. Owner: Mohammed Ayman.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FLASK_CONFIG=production
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
RUN useradd --create-home finpact && chown -R finpact /app
USER finpact
WORKDIR /app/src
EXPOSE 5000
# wsgi.py calls create_app(FLASK_CONFIG); there is no global app in app.py (Bonus 1B).
CMD ["flask", "--app", "wsgi", "run", "--host=0.0.0.0", "--port=5000", "--cert=adhoc"]
