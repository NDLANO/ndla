FROM python:3.11-alpine
COPY requirements.txt /
RUN pip install -r requirements.txt

COPY index_api.py /
CMD ["python", "index_api.py"]
