FROM python:3.11-alpine

ENV NDLA_HOME=/ndla
ENV NDLA_DEPLOY=/ndla/deploy
ENV NDLA_DISABLE_DECRYPT=true

RUN apk add --no-cache gcc \
    musl-dev \
    python3-dev \
    libffi-dev \
    git \
    kubectl
RUN pip install poetry==2.1.3
RUN mkdir -p /ndla/deploy/config/secrets && \
    mkdir -p /ndla/deploy/scripts/ && \
    mkdir -p /ndla/deploy/config/terraform/kubernetes

WORKDIR /ndla/deploy

COPY pyproject.toml poetry.lock ./
RUN touch README.md

COPY config/terraform/scripts/sitemap/run-sitemap.sh ./
COPY config/secrets/deploy_environment ./config/secrets
COPY config/auth0-config.yml ./config
COPY config/terraform ./config/terraform/kubernetes

COPY scripts/ ./scripts

RUN poetry -C $NDLA_DEPLOY install

ENTRYPOINT [ "/ndla/deploy/run-sitemap.sh" ]
