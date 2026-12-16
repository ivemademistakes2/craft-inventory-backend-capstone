# Starts from a lightweight Python 3.12 base image so the container already has Python ready to go without a bunch of extras
FROM python:3.12-slim

# Sets /app as the main folder inside the container where everything else will live and run
WORKDIR /app

# Copies requirements.txt over for caching so Docker can reuse the "install deps" layer when only app code changes
COPY requirements.txt .

# Installs everything from requirements.txt inside the container image
RUN pip install --no-cache-dir -r requirements.txt

# Copies the rest of my project inside the container
COPY . .

# Tells the container how to start the app: launch my Flask app factory via gunicorn on port 8000, listening on all interfaces
CMD ["gunicorn", "-b", "0.0.0.0:8000", "app:create_app()"]