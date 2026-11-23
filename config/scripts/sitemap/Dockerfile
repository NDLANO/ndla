FROM ghcr.io/astral-sh/uv:0.13.9-python3.13-alpine@sha256:f3f098c0532abb45dd01362a6ea3585b8b4cd53f0589be79efb8e529816637ce

ENV NDLA_HOME=/ndla
ENV NDLA_DEPLOY=/ndla/deploy
ENV NDLA_DISABLE_DECRYPT=true

RUN apk add --no-cache gcc \
    musl-dev \
    libffi-dev \
    git \
    kubectl

# renovate: datasource=docker depName=1password/op
ARG OP_VERSION=2.42.0
RUN ARCH=$(apk --print-arch) && \
    case "$ARCH" in \
        x86_64) OP_ARCH=amd64 ;; \
        aarch64) OP_ARCH=arm64 ;; \
        *) echo "Unsupported architecture: $ARCH" && exit 1 ;; \
    esac && \
    wget -O /tmp/op.zip "https://cache.agilebits.com/dist/1P/op2/pkg/v${OP_VERSION}/op_linux_${OP_ARCH}_v${OP_VERSION}.zip" && \
    unzip -o /tmp/op.zip -d /usr/local/bin op && \
    rm /tmp/op.zip

RUN mkdir -p /ndla/deploy/config/secrets && \
    mkdir -p /ndla/deploy/scripts/ && \
    mkdir -p /ndla/deploy/infra

WORKDIR /ndla/deploy

COPY pyproject.toml uv.lock ./
RUN touch README.md

COPY config/scripts/sitemap/run-sitemap.sh ./
COPY config/secrets/deploy_environment ./config/secrets
COPY config/auth0-config.yml ./config
COPY infra ./infra

COPY scripts/ ./scripts

RUN uv --directory $NDLA_DEPLOY sync --locked --compile-bytecode

ENTRYPOINT [ "/ndla/deploy/run-sitemap.sh" ]
