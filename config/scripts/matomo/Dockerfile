FROM matomo:5.14.2-fpm-alpine@sha256:4bb11d6b1051d868c7cd0472d015e1782ade843bf40ffdba3a7e77a5d7eb19dd

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
