FROM linuxserver/bookstack:26.09.2@sha256:33f61a72d9aaa021f7e687987b9fcb992673d9ca3fc08f63f5ddaddf59e94efc

COPY sitemap-script/php-generate-sitemap.php /

#Set these in the cronjob
ENV BS_URL=
ENV BS_TOKEN_ID=
ENV BS_TOKEN_SECRET=

COPY cronjob /etc/periodic/weekly

RUN ln -s /app/www/public/sitemap/sitemap.xml /app/www/public/sitemap.xml
