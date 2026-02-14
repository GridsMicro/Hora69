FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for swisseph and postgres
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Swiss Ephemeris data files would normally be here
# In a real app, we might download them or mount them
# For this demo, we use the built-in ones or standard paths

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
