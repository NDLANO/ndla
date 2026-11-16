FROM linuxserver/bookstack:26.09.3@sha256:42d8c8a5b74e2fd8613547ce14a1c011293765ceb3cd50ef4e751597b457798b

COPY sitemap-script/php-generate-sitemap.php /

#Set these in the cronjob
ENV BS_URL=
ENV BS_TOKEN_ID=
ENV BS_TOKEN_SECRET=

COPY cronjob /etc/periodic/weekly

RUN ln -s /app/www/public/sitemap/sitemap.xml /app/www/public/sitemap.xml
