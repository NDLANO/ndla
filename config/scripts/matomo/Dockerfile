FROM matomo:5.14.0-fpm-alpine@sha256:cb274827c60aebb10858e8722c02623b1b62f2806c7eb52d9bc748268badf022

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
