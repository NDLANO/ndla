# TODO: Rewrite to python3
FROM python:2-alpine
COPY index_searchapi.py /
COPY requirements.txt /
RUN pip install -r requirements.txt
CMD ["python", "-c", "import index_searchapi; print(index_searchapi.lambda_handler(None, None))"]
