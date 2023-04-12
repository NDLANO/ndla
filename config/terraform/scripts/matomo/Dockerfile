FROM matomo:4.13-fpm-alpine

# Add auto archiving script to crontab
COPY archive-reports /
RUN cat /archive-reports >> /etc/crontabs/root

# Start crontab daemon in entrypoint script
RUN sed -i 's/exec \"$@\"/crond\n\nexec \"$@\"/g' /entrypoint.sh
