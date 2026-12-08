FROM linuxserver/bookstack:26.09.3@sha256:b78cfdc9035b4edc0195901fdf655591ddfce7245ebd5e282af5fdbef2fe1220

COPY sitemap-script/php-generate-sitemap.php /

#Set these in the cronjob
ENV BS_URL=
ENV BS_TOKEN_ID=
ENV BS_TOKEN_SECRET=

COPY cronjob /etc/periodic/weekly

RUN ln -s /app/www/public/sitemap/sitemap.xml /app/www/public/sitemap.xml
