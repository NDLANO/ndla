FROM matomo:5.14.2-fpm-alpine@sha256:19625e90ba4f3d6b3b03fd516fe4e356d1a074b942906d88bc8899e51c80d93e

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
