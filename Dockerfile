FROM python:3-alpine

ENV NDLA_ENVIRONMENT "local"
ENV NDLA_HOME "/ndla"
ENV NDLA_DEPLOY "/ndla-deploy"

# Lets use bash rather than ash so autocompletion in the container works too
RUN sed -i 's/\/bin\/ash/\/bin\/bash/' /etc/passwd
RUN echo 'eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"' > ~/.profile

# Install dependencies from repositories
RUN apk add --no-cache \
            curl \
            git \
            postgresql-dev \
            gcc \
            musl-dev \
            python3-dev \
            libffi-dev \
            libressl-dev \
            make \
            openssl \
            ncurses \
            docker-cli \
            bash \
            openssh-client \
            openjdk8 \
            gnupg \
            libmagic

# Adds entrypoint with ndla-init
ADD entry.sh /opt/entry.sh
RUN chmod +x /opt/entry.sh
ENTRYPOINT ["/opt/entry.sh"]

# Install python dependencies
COPY ./scripts/pyshare/requirements.txt /
RUN pip3 install --no-cache-dir --upgrade pip && \
    pip3 install --no-cache-dir -r /requirements.txt && \
    pip3 install --no-cache-dir docker-compose

# Install kubectl
RUN curl -L https://storage.googleapis.com/kubernetes-release/release/$(curl -s https://storage.googleapis.com/kubernetes-release/release/stable.txt)/bin/linux/amd64/kubectl > /usr/bin/kubectl && \
    chmod +x /usr/bin/kubectl && \
    mkdir -p ~/.kube

# Install aws-iam-authenticator
RUN curl -L https://amazon-eks.s3-us-west-2.amazonaws.com/1.12.7/2019-03-27/bin/linux/amd64/aws-iam-authenticator > /usr/bin/aws-iam-authenticator && \
    chmod +x /usr/bin/aws-iam-authenticator

# Install helm and push plugin
RUN curl -L https://get.helm.sh/helm-v3.2.0-linux-amd64.tar.gz > /tmp/helm.tar.gz && \
    tar xvzf /tmp/helm.tar.gz -C /tmp/ && mv /tmp/linux-amd64/helm /usr/bin && \
    chmod +x /usr/bin/helm && \
    helm plugin install https://github.com/chartmuseum/helm-push

# Install terraform
RUN curl -L https://releases.hashicorp.com/terraform/0.12.3/terraform_0.12.3_linux_amd64.zip | unzip - && \
  mv /terraform /usr/bin/terraform && \
  chmod +x /usr/bin/terraform

# Install linkerd cli
RUN curl -L https://github.com/linkerd/linkerd2/releases/download/stable-2.6.0/linkerd2-cli-stable-2.6.0-linux > /usr/bin/linkerd && \
    chmod +x /usr/bin/linkerd

# Install sbt
COPY ./config/sbt_credentials_plugin /root/.sbt/1.0/plugins/credentials.sbt
COPY ./config/sbt_credentials /root/.sbt/.credentials
COPY ./config/sbt_repositories /root/.sbt/repositories
RUN curl -L https://piccolo.link/sbt-1.2.8.tgz > /opt/sbt.tgz && \
    tar xvf /opt/sbt.tgz -C /opt/ && \
    rm -rf /opt/sbt.tgz
ENV PATH="/opt/sbt/bin:${PATH}"

# Workaround for timezone mismatch which causes some sbt tests to fail
ENV SBT_OPTS="-Duser.timezone=CET -Xmx4G"

# Install blackbox
RUN git clone https://github.com/StackExchange/blackbox.git /tmp/blackbox && mv /tmp/blackbox/bin/* /usr/bin/

# Copy deploy repository
COPY . /tmp/ndla-deploy

# Clone with --depth 1 to save space in directory
RUN git clone --depth 1 file:///tmp/ndla-deploy /ndla-deploy

# Remove tmp files and create needed directories
RUN rm -rf /tmp/* && \
    mkdir -p /ndla/deploy && \
    mkdir -p /tmp/.ssh && \
    mkdir -p /ndla


# Setting up nexus repo for sbt
ENV NEXUS_HOST="https://nexus.knowit.no/nexus/"

# Find kubeconfig files in repository
RUN for config in `find /ndla-deploy -name "kubeconfig*eks-cluster"`; do \
      echo $config >> /kubeconfigs; \
    done

# Write a merged version of the kube configs to ~/.kube/config
RUN KUBECONFIG=$(cat kubeconfigs | paste -sd ":" -) kubectl config view --raw > ~/.kube/config

# Set docker version to be used for release
ENV DOCKER_API_VERSION='1.38'