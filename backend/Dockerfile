FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100 \
    GROQ_API_KEY=""

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      wget unzip ca-certificates git && \
    rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt && \
    pip install --no-cache-dir checkov

# Install Terraform (CLI), tflint, tfsec, and OPA in a minimal way.
RUN wget -q https://releases.hashicorp.com/terraform/1.8.5/terraform_1.8.5_linux_amd64.zip -O /tmp/terraform.zip && \
    unzip /tmp/terraform.zip -d /usr/local/bin && \
    rm /tmp/terraform.zip && \
    wget -q https://github.com/terraform-linters/tflint/releases/download/v0.51.1/tflint_linux_amd64.zip -O /tmp/tflint.zip && \
    unzip /tmp/tflint.zip -d /usr/local/bin && \
    rm /tmp/tflint.zip && \
    wget -q https://github.com/aquasecurity/tfsec/releases/download/v1.28.10/tfsec-linux-amd64 -O /usr/local/bin/tfsec && \
    chmod +x /usr/local/bin/tfsec && \
    wget -q https://openpolicyagent.org/downloads/v0.68.0/opa_linux_amd64_static -O /usr/local/bin/opa && \
    chmod +x /usr/local/bin/opa

COPY backend /app/backend

ENV PYTHONPATH=/app/backend

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

