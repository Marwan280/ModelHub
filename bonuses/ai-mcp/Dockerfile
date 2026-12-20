FROM python:3.12-slim
WORKDIR /opt/modelhub
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
COPY migrations migrations
COPY server.py service.py access.py bootstrap.py agent.html ./
RUN useradd --system modelhub
USER modelhub
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
