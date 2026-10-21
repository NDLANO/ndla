FROM linuxserver/bookstack:23.12.3@sha256:d1e7aa393617d4457fd7b72f83a31721961720a3642acbd0ac14a0c9160424ac

COPY sitemap-script/php-generate-sitemap.php /

#Set these in the cronjob
ENV BS_URL=
ENV BS_TOKEN_ID=
ENV BS_TOKEN_SECRET=

COPY cronjob /etc/periodic/weekly

RUN ln -s /app/www/public/sitemap/sitemap.xml /app/www/public/sitemap.xml