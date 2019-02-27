# TODO: Rewrite to python3
FROM python:2-alpine
COPY publish_articles.py /
COPY SlackClient.py /
COPY DraftApiClient.py /
COPY requirements.txt /
RUN pip install -r requirements.txt
CMD ["python", "-c", "import publish_articles; print(publish_articles.lambda_handler(None, None))"]
