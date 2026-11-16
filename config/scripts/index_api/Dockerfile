FROM python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e
COPY requirements.txt /
RUN pip install -r requirements.txt

COPY index_api.py /
CMD ["python", "index_api.py"]
