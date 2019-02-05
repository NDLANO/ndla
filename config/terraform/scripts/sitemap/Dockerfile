FROM python:3-alpine

RUN mkdir /pyshare

COPY ../../../auth0-config.yml /
COPY ../../../../scripts/pyshare/__init__.py /pyshare
COPY ../../../../scripts/pyshare/sitemap.py /pyshare
COPY ../../../../scripts/pyshare/s3.py /pyshare
COPY ../../../../scripts/pyshare/ndla_settings.py /pyshare
COPY ../../../../scripts/pyshare/ndla_utils.py /pyshare
COPY ../../../../scripts/pyshare/ndla_boto3.py /pyshare
COPY ../../../../scripts/pyshare/ssh_utils.py /pyshare
COPY ../../../../scripts/pyshare/kubectl.py /pyshare
COPY ../../../../scripts/pyshare/ApiClientWithAuth.py /pyshare
COPY ../../../../scripts/pyshare/sitemaps/ /pyshare
COPY ../../../../scripts/pyshare/ApiClients/ /pyshare

COPY requirements.txt /
RUN pip install -r requirements.txt
