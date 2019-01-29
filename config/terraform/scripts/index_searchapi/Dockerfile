FROM python:2-alpine
COPY index_searchapi.py /
COPY requirements.txt /
RUN pip install -r requirements.txt
CMD ["python", "/index_searchapi.py"]
