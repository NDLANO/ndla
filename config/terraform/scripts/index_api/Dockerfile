FROM python:3-alpine
COPY index_api.py /
COPY requirements.txt /
RUN pip install -r requirements.txt
CMD ["python", "-c", "import index_api; print(index_api.lambda_handler(None, None))"]