FROM ghcr.io/astral-sh/uv:python3.13-alpine

ENV NDLA_HOME=/ndla
ENV NDLA_DEPLOY=/ndla/deploy
ENV NDLA_DISABLE_DECRYPT=true

RUN apk add --no-cache gcc \
    musl-dev \
    libffi-dev \
    git \
    kubectl
RUN mkdir -p /ndla/deploy/config/secrets && \
    mkdir -p /ndla/deploy/scripts/ && \
    mkdir -p /ndla/deploy/config/terraform/kubernetes

WORKDIR /ndla/deploy

COPY pyproject.toml uv.lock ./
RUN touch README.md

COPY config/terraform/scripts/sitemap/run-sitemap.sh ./
COPY config/secrets/deploy_environment ./config/secrets
COPY config/auth0-config.yml ./config
COPY config/terraform ./config/terraform/kubernetes

COPY scripts/ ./scripts

RUN uv --directory $NDLA_DEPLOY sync --locked --compile-bytecode

ENTRYPOINT [ "/ndla/deploy/run-sitemap.sh" ]
