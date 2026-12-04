# The demonstration server in a container. Build and start it with tools/demo/start.sh, or by hand:
#   podman build -t premium-audit-demo -f Containerfile .
#   podman run --rm -p 127.0.0.1:8080:8080 premium-audit-demo
FROM docker.io/library/python:3.13-slim

# poppler draws the pages of the case documents
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements-demo.txt .
RUN pip install --no-cache-dir -r requirements-demo.txt

COPY cases cases
COPY applications applications
COPY reference reference
COPY schemas schemas
COPY tools tools
COPY site site
COPY docs docs
RUN python site/build.py

# Runs and page images are written under /data, which is a scratch folder. A reset deletes a run. Stopping the container deletes all of it.
RUN useradd --create-home demo && mkdir /data && chown demo /data
USER demo
ENV DEMO_RUNS=/data/runs DEMO_CACHE=/data/cache PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "tools/demo/serve.py", "--host", "0.0.0.0", "--port", "8080"]
