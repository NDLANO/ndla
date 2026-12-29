FROM matomo:6.0.1-fpm-alpine@sha256:017328b1f93810aefdfefe0b65eac51a9fe5af4edf9cfdca84df31017b7d8137

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
