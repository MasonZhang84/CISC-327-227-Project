# Equipment Rental Management (CISC 327 A4)
# Build:  docker build -t cisc327-a4 .
# Run:    docker run --rm -p 5000:5000 cisc327-a4
FROM python:3.12-slim

# No .pyc files in the image; print logs straight to the terminal
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first so this layer is cached between code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app (.dockerignore keeps out tests, venvs, caches and git files)
COPY . .

# Don't run the server as root
RUN useradd --create-home appuser
USER appuser

EXPOSE 5000

# run.py calls app.run(debug=True), which listens only on 127.0.0.1 (not
# reachable from outside the container) and turns on the debugger. The Flask
# CLI serves the same app on all interfaces with the debugger off.
CMD ["flask", "--app", "run:app", "run", "--host=0.0.0.0", "--port=5000"]
