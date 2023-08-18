FROM matomo:4.15.1-fpm-alpine

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

# Add auto archiving script to crontab
COPY archive-reports /
RUN cat /archive-reports >> /etc/crontabs/www-data

# Start crontab daemon in entrypoint script
RUN sed -i 's/exec \"$@\"/crond\n\nexec \"$@\"/g' /entrypoint.sh
