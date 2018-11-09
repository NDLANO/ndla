FROM amazonlinux:latest
RUN yum -y install which wget unzip aws-cli python3
WORKDIR /tmp
RUN wget https://bootstrap.pypa.io/3.3/get-pip.py
ADD requirements.txt /tmp/requirements.txt
RUN python3 /tmp/get-pip.py && pip3 install -r requirements.txt
ADD fetch_and_run.sh /usr/local/bin/fetch_and_run.sh
RUN chmod 555 /usr/local/bin/fetch_and_run.sh
USER nobody
ENTRYPOINT ["/usr/local/bin/fetch_and_run.sh"]
