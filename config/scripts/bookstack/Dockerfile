FROM linuxserver/bookstack:26.09.2@sha256:f9de4213499f892570a93368aded13836c421b0f166f9d85be4d7b223071f7fd

COPY sitemap-script/php-generate-sitemap.php /

#Set these in the cronjob
ENV BS_URL=
ENV BS_TOKEN_ID=
ENV BS_TOKEN_SECRET=

COPY cronjob /etc/periodic/weekly

RUN ln -s /app/www/public/sitemap/sitemap.xml /app/www/public/sitemap.xml
