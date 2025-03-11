FROM matomo:5.2.2-fpm-alpine

# suid needed to run crontab as www-data
RUN apk add --update busybox-suid

# Add auto archiving script to crontab
COPY archive-reports /
COPY entrypoint_wrapper.sh /
RUN cat /archive-reports >> /etc/crontabs/www-data

# Start crontab daemon in entrypoint script
RUN /entrypoint-wrapper.sh
