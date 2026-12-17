FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --no-create-home modelhub

COPY app/ app/
COPY migrations/ migrations/
COPY run.py .

USER modelhub
EXPOSE 8000

CMD ["sh", "-ec", "flask --app run db upgrade && exec gunicorn --no-control-socket --bind 0.0.0.0:8000 --access-logfile - run:app"]
