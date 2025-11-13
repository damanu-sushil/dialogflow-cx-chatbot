FROM python:3.12-slim

# Prevent interactive prompts during apt installs
ENV DEBIAN_FRONTEND=noninteractive

# Install dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Copy source code
WORKDIR /app
COPY . .

# Install Python dependencies
RUN python --version
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir gunicorn gevent
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 9000


# ENV ENV_VAR=PRODUCTION

CMD ["gunicorn", "-w", "4", "-k", "gevent", "main:app", "-b", "0.0.0.0:9000"]