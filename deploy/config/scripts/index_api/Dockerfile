FROM python:3.13-alpine@sha256:b47659d21a60135f52f162f9a9234784dcef99bdbaf6cd57c8486bfd0eddb29d
COPY requirements.txt /
RUN pip install -r requirements.txt

COPY index_api.py /
CMD ["python", "index_api.py"]
