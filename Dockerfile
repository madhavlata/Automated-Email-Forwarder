FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# We use gunicorn instead of flask run for production,
# but since APScheduler is running in the background, we only want 1 worker.
# OR we simply run app.py directly for this setup.
RUN pip install gunicorn

COPY . .

EXPOSE 5000

# Start app.py directly so APScheduler runs properly in the main process
CMD ["python", "app.py"]
