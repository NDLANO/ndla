FROM matomo:5.14.0-fpm-alpine@sha256:775ce561aa65f2acfbdb32ff9cecad1938d6b359797907b13c78b26ac58988cd

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
