FROM matomo:5.14.0-fpm-alpine@sha256:aabb65bcc2d4785e98b1a41983a9d8de38e1d4dc50f7c19be5411a5309cea9ea

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
