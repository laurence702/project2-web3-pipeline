FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and config
COPY src/ src/
COPY .env .

# Set PYTHONPATH
ENV PYTHONPATH=/app/src

# Default command to run the pipeline
CMD ["python", "src/pipeline.py"]
