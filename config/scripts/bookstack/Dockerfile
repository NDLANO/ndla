FROM linuxserver/bookstack:26.09.2@sha256:da6324232770050b7d5f6222e8f4e223f1c688363b02ebb3c15a7546dd7133d5

COPY sitemap-script/php-generate-sitemap.php /

#Set these in the cronjob
ENV BS_URL=
ENV BS_TOKEN_ID=
ENV BS_TOKEN_SECRET=

COPY cronjob /etc/periodic/weekly

RUN ln -s /app/www/public/sitemap/sitemap.xml /app/www/public/sitemap.xml
