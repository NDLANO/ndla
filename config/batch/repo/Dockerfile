FROM amazonlinux:latest
RUN yum -y install which wget unzip aws-cli python3 python3-pip git
WORKDIR /tmp
ADD requirements.txt /tmp/requirements.txt
RUN pip3 install -r requirements.txt
ADD fetch_and_run.sh /usr/local/bin/fetch_and_run.sh
RUN chmod 555 /usr/local/bin/fetch_and_run.sh
USER nobody
ENTRYPOINT ["/usr/local/bin/fetch_and_run.sh"]
