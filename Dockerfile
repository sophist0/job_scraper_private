# Use a lightweight official Python 3.9 base image
FROM python:3.9-slim

# Prevent Python from writing pyc files to disk and buffer stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory
WORKDIR /app

# Create a dedicated non-root user and group for security
RUN groupadd -r jobgroup && useradd -r -g jobgroup jobuser

# Copy requirements file first for caching optimization
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY job_searcher /app/job_searcher

# Create results output directory and assign permissions to non-root user
RUN mkdir -p /app/job_results && chown -R jobuser:jobgroup /app

# Switch to the non-root user
USER jobuser

# Define volume for data persistence on host
VOLUME [ "/app/job_results" ]

# Set entrypoint to run the CLI tool
ENTRYPOINT [ "python", "-m", "job_searcher.main" ]
