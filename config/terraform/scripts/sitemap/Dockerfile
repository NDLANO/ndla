FROM python:3

ENV NDLA_HOME=/ndla
ENV NDLA_DEPLOY=/ndla/deploy
ENV NDLA_DISABLE_DECRYPT=true

RUN mkdir -p /ndla/deploy/config/secrets && \
    mkdir -p /ndla/deploy/scripts/pyshare

WORKDIR /ndla/deploy

COPY config/secrets/deploy_environment ./config/secrets
COPY config/auth0-config.yml ./config
COPY scripts/pyshare/__init__.py ./scripts/pyshare
COPY scripts/pyshare/sitemap.py ./scripts/pyshare
COPY scripts/pyshare/s3.py ./scripts/pyshare
COPY scripts/pyshare/ndla_settings.py ./scripts/pyshare
COPY scripts/pyshare/ndla_utils.py ./scripts/pyshare
COPY scripts/pyshare/ndla_boto3.py ./scripts/pyshare
COPY scripts/pyshare/ssh_utils.py ./scripts/pyshare
COPY scripts/pyshare/kubectl.py ./scripts/pyshare
COPY scripts/pyshare/ApiClientWithAuth.py ./scripts/pyshare

COPY scripts/pyshare/sitemaps/ ./scripts/pyshare/sitemaps
COPY scripts/pyshare/ApiClients/ ./scripts/pyshare/ApiClients

COPY scripts/pyshare/requirements.txt .

RUN pip install -r requirements.txt
