FROM matomo:5.14.2-fpm-alpine@sha256:43f4c619873154350c8a8cdf6dd4dcf046cdf827a8a931241e61cf6a94566c9e

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

COPY archive-reports /
COPY crond-setup.sh /

RUN sed -i '$d' /entrypoint.sh && cat /crond-setup.sh >> /entrypoint.sh && echo 'exec "$@"' >> /entrypoint.sh
