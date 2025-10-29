# Deploy

Scripts and environment setup for NDLA-components.
Windows users, see bottom of page.

## Scripts

Contains scripts used for administrative tasks for the ndla components.

## New developer

### Add AWS user

1. Someone with administrative access adds a new username in the file [iam_admin.tf](/config/terraform/kubernetes/test/iam_admin.tf) and [main.tf](/config/terraform/kubernetes/environment/main.tf)
2. Run `ndla aws plan test`
3. Run `ndla aws apply test`
4. Give new user a password in iam-console [IAM Console](https://us-east-1.console.aws.amazon.com/iamv2/home?region=eu-west-1#/users).

   - ![Fill out the form like the following](/img/add_pwd_to_user.png)

5. Tell user to create access-keys in the IAM Console for use as environment variables

### Setup environment

### Setup docker

Setup docker:

<details>
   <summary>Linux</summary>
   Follow the regular install guide at https://docs.docker.com/install/
</details>

<details>
   <summary>MacOS</summary>
   To avoid paying for docker-desktop licenses we recommend using [rancher](https://rancherdesktop.io/) or [colima](https://github.com/abiosoft/colima) as a virtual machine manager.
   Install rancher and the docker-cli with:

Open the "Rancher Desktop" program and use the `dockerd` runtime (Others may also work, but `dockerd` is tested).

```sh
brew install --cask rancher
brew install docker
```

</details>

<details>
   <summary>Windows</summary>
   For windows we recommend to use WSL2 and follow the regular install guide for linux.
   You can point the windows-cli to the WSL virtual machine with the `DOCKER_HOST` environment variable if you need it to work.
</details>

And docker compose (Only required for deploying natively):
https://docs.docker.com/compose/install/

#### Setup

For sbt to work as expected with nexus etc. use Java 11.

The following needs to be added to your `~/.bash_profile`.
IDs and keys must be generated / obtained by someone with access.
(_Note: For some set-ups (e.g. `bash` in `gnome-terminal`), `.bash_profile` isn't automatically read. For cases like this, add `. ~/.bash_profile` at the bottom of your `~/.bashrc`_)

    # Path to where NDLA-repos are located. E.g:
    export NDLA_HOME=/home/user/sandboxes/ndla

    # Path to the deploy repo. E.g:
    export NDLA_DEPLOY=$NDLA_HOME/deploy

    # Your AWS_ACCESS_KEY_ID
    export AWS_ACCESS_KEY_ID=<your aws key here>

    # Your AWS_SECRET_ACCESS_KEY
    export AWS_SECRET_ACCESS_KEY=<your secret aws key here>

    # The default region for amazon
    export AWS_DEFAULT_REGION=eu-west-1

    # Setup `ndla` command alias
    eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"

    # Optional tab-completion script (requires installed and activated argcomplete https://kislyuk.github.io/argcomplete/#installation)
    eval "$(register-python-argcomplete ndla)"

Managing versions of installed dependencies can be annoying, we recommend using a version manager, like [asdf](https://asdf-vm.com) or [mise](https://mise.jdx.dev)

Download and install sbt from http://www.scala-sbt.org/download.html

Create the sbt-repositories file: ~/.sbt/repositories

    [repositories]
      local
      sbt: https://repo.typesafe.com/typesafe/ivy-releases/, [organization]/[module]/(scala_[scalaVersion]/)(sbt_[sbtVersion]/)[revision]/[type]s/[artifact](-[classifier]).[ext]
      maven-central: https://repo1.maven.org/maven2/

Remember to use correct License-header for every source file
The following header should be present in the top of all source-code files:
(The snippet is a Copyright-profile for IntelliJ)

    Part of NDLA $module.name.
    Copyright (C) $today.year NDLA

    See LICENSE

Install terraform (Make sure to get the version specified in the [environment files](./config/terraform/kubernetes/test/config.tf))

    # OSX
    brew install terraform

    # Linux
    # Download .zip file from https://www.terraform.io/downloads.html
    # Unpack and install (/usr/local/, maybe?)
    # Update PATH

    # Using asdf
    $ asdf plugin add terraform && asdf install terraform 1.13.4 && asdf global terraform

    # Using mise
    $ mise use terraform@1.13.4

Install python & dependencies

The project requires Python 3.x with [`uv`](https://docs.astral.sh/uv/getting-started/installation/).
Running the project with `uv` will automatically download dependencies.

<details>
    <summary>pg_config executable not found</summary>
    (You might get the following error while installing python requirements: `Error: pg_config executable not found` This is due to pg_config requiring python-dev dependencies. On Ubuntu you can solve this error by running:

        sudo apt install libpq-dev python3-dev

    and installing python requirements again)

</details>

Install kubectl

To be able to release and deploy components to the kubernetes environments you will need to setup [Kubectl](https://kubernetes.io/docs/reference/kubectl/kubectl/)

An installation guide can be found [here](https://kubernetes.io/docs/tasks/tools/install-kubectl/).
Make sure you install maximum 1 version above the kubernetes version we are targeting (Ex: We are currently targeting 1.30, so 1.31 can be installed).

Kubectl also requires [aws-iam-authenticator](https://docs.aws.amazon.com/eks/latest/userguide/install-aws-iam-authenticator.html).
This just needs exist on your PATH.

Another requirement for deploying and releasing components is [Helm (v3)](https://helm.sh/):

<details>
  <summary>Configuring kubectl & helm</summary>

  We have a command for setting up the kubectl configuration.
  This requires the python dependencies to be installed, as well as [awscli v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html).

```sh
# If using asdf
$ asdf plugin-add awscli && asdf install awscli 2.8.2 && asdf global awscli

$ ndla env kubeconfig
```

</details>

### Common commands

<details>
  <summary>Common commands</summary>

### Release a component (This should automatically happen when pushed to master)

    # Release image api
    ndla release image-api

### Set up local database

    ndla deploy local postgres

    # Increase number of connections
    docker exec -it postgres bash
    # edit /var/lib/postgresql/data/postgresql.conf and set max connections to 1000
    docker restart postgres

### Deploy a component

    # Deply all to local
    ndla deploy local all

    # Deploy snapshots to local
    ndla deploy local api-gateway
    ndla deploy local search-engine
    ndla deploy local image-api

    # Deploy to <environment>
    ndla deploy <environment> image-api <version/latest>

    # Deploy to production
    ndla deploy prod image-api <version>

### Index the search-engine for a component

    ndla index build <environment> <component>

### Set up api-gateway before first use

    ndla deploy local api-gateway
    ndla gateway migrate local --init
    ndla gateway configure local

### Upgrading api-gateway without downtime

    ndla gateway migrate <env>
    # deploy new version
    ndla gateway migrate <env> --finish

### Copying remote database to local (requires `pg_dump`, `pg_restore` and a local postgres running)

    ndla migrate db test local -c article-api -c draft-api # Use -c for each component you want to copy database from

</details>

#### Helm variables

When installing preexisting charts from a helm repo we sometimes want to override some variables.
But since helm doesn't allow templating in `values.yaml` files, we do this via `--set` from a wrapper script when deploying.

The settings can be specified in the list in `scripts/pyshare/componentinfo.py`.

### Folder structure

**bin/**
Contains the ndla executable.

**pyshare/**
The actual python scripts, as well as shared data or script fragments.

**pyshare/test**
Tests for the python scripts in pyshare. Using the pytest framework (http://docs.pytest.org/en/latest/) and run by typing `py.test` in the terminal.
_Note: It may be run from any folder as it will search for tests recursively in all subfolders and run the ones found)._

## Environments

Contains configuration files for each environment. One folder per environment.
Each environment folder is expected to contain a folder called 'amazon/' containing a file called aws-information.yml.
This file is maintained by the 'ndla-aws-verify' script and should normally not be edited manually.
Additionaly each environment folder contains configurationfiles for components.
It is expected that each component has exactly one configuration file.

### Example configuration for image-api.properties

    APPLICATION_PORT=80
    HOST_LOG_VOLUME=$NDLA_HOME/log
    DOCKER_LOG_VOLUME=/log
    HOST_BIND_PORT=5000

### How to set up a new Amazon environment

1. If the environment is supposed to run in a separate account follow the steps specified in `CreateNewEnvironmentInSeparateAccountHowto.md`

### Secrets

Some secrets like global access keys are encrypted in this repo using blackbox (https://github.com/StackExchange/blackbox). These files normally ends in .gpg.

In order to encrypt a new file you need to run `blackbox_register_new_file FILENAME`. (See https://github.com/StackExchange/blackbox#overview for more details).

The first time you use blackbox, you need to be enrolled as a user:

1. [Install blackbox](https://github.com/StackExchange/blackbox#installation-instructions)
2. Generate a gpg-key if you don't have any.
   - On mac install gpg (`brew cask install gpgtools`, `brew install gpg`), run `gpg --gen-key`
   - Note. Be sure to use gpg version 2.1.21 or newer...
3. Follow the rest of the steps in the [documentation](https://github.com/StackExchange/blackbox#how-to-indoctrinate-a-new-user-into-the-system) WITH THE FOLLOWING CHANGE:
   - In GPG ver.2.1 the `pubring.gpg` file format was abandoned in favor of `pubring.kbx` (https://www.gnupg.org/faq/whats-new-in-2.1.html)
     Because gpg doesn't import the `kbx` format natively, you have to use this combination in order to import the keys: `gpg --keyring .blackbox/pubring.kbx --export | gpg --import` (ref. https://github.com/StackExchange/blackbox/issues/184#issuecomment-286592059)

### API Gateway

The system uses Kong as an API Gateway.
The file `config/api-gateway-config.yml` is the basis for the configuration of the gateway. This file is used to generate secrets stored in the k8s environmnts.

To configure the API Gateway run the following command `ndla kong generate_config <env>` to generate for given environment. The config is then applied using terraform.

### Auth0

The system uses Auth0 as an authentication service (online).
The configuration of the authentication service is defined in terraform in the files in `config/terraform/kubernetes/auth0/`.

To configure Auth0 run the following command `ndla auth config <env>` to apply the configuration for the given environment.

#### New terraform infrastructure documentation

See [kubernetes/README.md](./config/terraform/kubernetes/README.md)

## Windows setup

All configuration above applies, but here are some tips for windows users.

### Use Bash for Windows, or any linux distro available on the windows store!

The code in this repo will not work on regular windows. You even have to check out this repository using bash to get the
scripts to work, because of a symlink in the scripts/bin directory. It is recommended to use vscode if you are using WSL.

### Symlink your code from windows to linux

If you create a symlink to your code repository in the windows filesystem from the linux filesystem, you can use your favourite
programming tools in windows, but still use the scripts in this repository from bash.

### Install Docker for windows.

The docker daemon does not run inside bash, but have to run as a service in windows. Configure your environment using
[this page](https://blog.jayway.com/2017/04/19/running-docker-on-bash-on-windows/)
