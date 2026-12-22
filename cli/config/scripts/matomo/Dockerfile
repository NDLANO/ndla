FROM matomo:6.0.0-fpm-alpine@sha256:b0a4a58de79a693fe369af90f93f92a1e6e3d9ca28676b419cf0da02459f5ae4

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
