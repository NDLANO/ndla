FROM python:3-alpine

ENV NDLA_ENVIRONMENT "local"
ENV NDLA_HOME "/ndla"
ENV NDLA_DEPLOY "/ndla/deploy"

# Lets use bash rather than ash so autocompletion in the container works too
RUN sed -i 's/\/bin\/ash/\/bin\/bash/' /etc/passwd
RUN echo 'eval "$(/ndla/deploy/scripts/bin/ndla init -)"' > ~/.profile

# Install dependencies from repositories
RUN apk update
RUN apk add python3 \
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
            docker \
            bash \
            bash-doc \
            bash-completion \
            openssh-client

# Adds entrypoint with ndla-init
ADD entry.sh /opt/entry.sh
RUN chmod +x /opt/entry.sh
ENTRYPOINT ["/opt/entry.sh"]

# Install python dependencies
COPY ./scripts/pyshare/requirements.txt /
RUN pip3 install -r /requirements.txt

# Install kubectl
RUN curl -L https://storage.googleapis.com/kubernetes-release/release/$(curl -s https://storage.googleapis.com/kubernetes-release/release/stable.txt)/bin/linux/amd64/kubectl > /usr/bin/kubectl

# Install aws-iam-authenticator
RUN curl -L https://amazon-eks.s3-us-west-2.amazonaws.com/1.12.7/2019-03-27/bin/linux/amd64/aws-iam-authenticator > /usr/bin/aws-iam-authenticator

# Install helm
RUN curl -L https://raw.githubusercontent.com/helm/helm/master/scripts/get | bash
RUN helm init --client-only
# Install helm plugin
RUN helm plugin install https://github.com/chartmuseum/helm-push

# Install terraform
RUN curl -L https://releases.hashicorp.com/terraform/0.11.11/terraform_0.11.11_linux_amd64.zip | unzip -
RUN mv /terraform /usr/bin/terraform

RUN chmod +x /usr/bin/terraform
RUN chmod +x /usr/bin/kubectl
RUN chmod +x /usr/bin/aws-iam-authenticator

RUN mkdir -p /ndla/deploy
RUN mkdir -p ~/.kube
RUN mkdir -p /tmp/.ssh

# Copy deploy repository
COPY . /ndla/deploy


# Find kubeconfig files in repository
RUN for config in `find /ndla/deploy -name "kubeconfig*eks-cluster"`; do \
      echo $config >> /kubeconfigs; \
    done

# Write a merged version of the kube configs to ~/.kube/config
RUN KUBECONFIG=$(cat kubeconfigs | paste -sd ":" -) kubectl config view --raw > ~/.kube/config




# TODO: Finn en måte å mounte releases cross platform(?)
# TODO: Kan vi få til autocompletion?
