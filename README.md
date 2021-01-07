# Deploy

Scripts and environment setup for NDLA-components.
Windows users, see bottom of page.

## Scripts

Contains scripts used for administrative tasks for the ndla components.
The scripts follows the [sub pattern from 37 signals](https://github.com/basecamp/sub)

### Setup environment

### Setup docker

Setup docker:
https://docs.docker.com/install/

And docker-compose (Only required for deploying natively):
https://docs.docker.com/compose/install/

<details>
  <summary>Setup natively `$ ndlan ...` (Preferred)</summary>
    
#### Setup natively

For sbt to work as expected with nexus etc. use Java 8.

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

    # Setup script tab-completion for ndla-scripts
    eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"

    # Set the url to artifact manager
    export NEXUS_HOST=https://nexus.knowit.no/nexus/

Managing versions of installed dependencies can be annoying, we recommend using a version manager, like [asdf](https://asdf-vm.com)

Download and install sbt

    # http://www.scala-sbt.org/download.html

Create the sbt-repositories file: ~/.sbt/repositories

    [repositories]
      local
      ndla-snapshots: https://nexus.knowit.no/nexus/content/repositories/ndla-snapshots/
      ndla-releases: https://nexus.knowit.no/nexus/content/repositories/ndla-releases/
      other: https://nexus.knowit.no/nexus/content/groups/public/
      sbt: https://repo.typesafe.com/typesafe/ivy-releases/, [organization]/[module]/(scala_[scalaVersion]/)(sbt_[sbtVersion]/)[revision]/[type]s/[artifact](-[classifier]).[ext]
      maven-central: https://repo1.maven.org/maven2/

Create the credentials file for sbt: ~/.sbt/.credentials

    realm=Sonatype Nexus Repository Manager
    host=nexus.knowit.no
    user=ndla
    password=***REMOVED***

Tell sbt to use the credentials file: ~/.sbt/1.0/plugins/credentials.sbt

    credentials += Credentials(Path.userHome / ".sbt" / ".credentials")

Remember to use correct License-header for every source file
The following header should be present in the top of all source-code files:
(The snippet is a Copyright-profile for IntelliJ)

    Part of NDLA $module.name.
    Copyright (C) $today.year NDLA

    See LICENSE

Install terraform

    # OSX
    brew install terraform

    # Linux
    # Download .zip file from https://www.terraform.io/downloads.html
    # Unpack and install (/usr/local/, maybe?)
    # Update PATH
    

Install kubectl

To be able to release and deploy components to the kubernetes environments you will need to setup [Kubectl](https://kubernetes.io/docs/reference/kubectl/kubectl/)

An installation guide can be found [here](https://kubernetes.io/docs/tasks/tools/install-kubectl/).
Make sure you install maximum 1 version above the kubernetes version we are targeting (Ex: We are currently targeting 1.17, so 1.18 can be installed).

Kubectl also requires [aws-iam-authenticator](https://docs.aws.amazon.com/eks/latest/userguide/install-aws-iam-authenticator.html).
This just needs exist on your PATH.


<details>
  <summary>Configuring kubectl</summary>
  
  Kubectl configs are not strictly necessary, since they are automatically used from within the repo, but if you want to use `kubectl` or `helm` directly, they can be found in:
  `config/terraform/kubernetes/<env>/kubeconfig_<env>-eks-cluster`.

  You can use `kubectl config view --raw` to combine these into one file by doing (After creating kube folder: `mkdir ~/.kube`).

  Ex for `test`,`staging`,`ff` and `prod` environments:
  ```
  KUBECONFIG=$NDLA_DEPLOY/config/terraform/kubernetes/test/kubeconfig_test-eks-cluster:$NDLA_DEPLOY/config/terraform/kubernetes/ff/kubeconfig_ff-eks-cluster:$NDLA_DEPLOY/config/terraform/kubernetes/staging/kubeconfig_staging-eks-cluster:$NDLA_DEPLOY/config/terraform/kubernetes/prod/kubeconfig_prod-eks-cluster kubectl config view --raw > ~/.kube/config
  ```
</details>

Another requirement for deploying and releasing components is [Helm (v3)](https://helm.sh/):

Our charts are stored in a [chartmuseum](https://github.com/helm/chartmuseum) repository.
Add the repository to your helm configuration like so:

    helm repo add ndla-charts https://charts.test.api.ndla.no \
        --username <username> \
        --password <password>

The username and password can be found in [secrets/ndla-chartmuseum.secrets.yml](./config/secrets/ndla-chartmuseum.secrets.yml)

To be able to publish charts to the repository we recommend using the [helm push plugin](https://github.com/chartmuseum/helm-push)
Which can be installed by running:

    helm plugin install https://github.com/chartmuseum/helm-push

Install python & dependencies

The project requires python 3.x with python dependencies found in `scripts/pyshare/requirements.txt`
After python is installed on your system you can install (Preferably in a [virtualenv](https://pypi.org/project/virtualenv/)) them by running `pip install -r $NDLA_DEPLOY/scripts/pyshare/requirements.txt`.

(You might get the following error while installing python requirements: `Error: pg_config executable not found` This is due to pg_config requiring python-dev dependencies. On Ubuntu you can solve this error by running:

    sudo apt install libpq-dev python3-dev

and installing python requirements again)

If you have setup all dependencies natively you can execute commands using `ndlan` rather than `ndla`.

</details>

<details>
  <summary>Setup in docker `$ ndla ...` (Discouraged)</summary>
    
#### Setup in docker
If you want a better developer experience follow the previous [native setup instead](#setup-natively).

To avoid forcing every developer to maintain the dependencies we use in this repository we tried to create a `Dockerfile`.
The experience isn't the best so we suggest installing dependencies natively instead. This is however still used on travis-ci.

Building the docker container is done on your local machine and requires `docker` and a few variables.

The following needs to be added to your `~/.bash_profile`.  
IDs and keys must be generated / obtained by someone with access.

    # Path to where NDLA-repos are located. E.g:
    export NDLA_HOME=/home/user/sandboxes/ndla

    # Path to the deploy repo. E.g:
    export NDLA_DEPLOY=$NDLA_HOME/deploy

    # AWS credentials
    export AWS_ACCESS_KEY_ID=<your aws key here>
    export AWS_SECRET_ACCESS_KEY=<your secret aws key here>
    export AWS_DEFAULT_REGION=eu-west-1

    # Setup script tab-completion for ndla-scripts
    eval "$($NDLA_DEPLOY/scripts/bin/ndla init -)"

Some functionality depends on a Personal Access Token from GitHub. You can create one [here](https://github.com/settings/tokens).  
Copy the new token, and add it to your `~./bash_profile`

    export GITHUB_NDLANO_TOKEN=<your token here>

Now you are done configuring the environment.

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
Contains the ndla executable. Is part of the sub-pattern.

**completions/**
Contains logic related to autocompleting and finding scripts. Is part of the sub-pattern.

**libexec/**
The actual scripts. These scripts are maintained by the ndla-developers.
New scripts should be put here and should be name `ndla-<name-of-script>`
For python scripts, only a wrapper is placed here, and the actual contents are placed in pyshare/ to have testability

**pyshare/**
The actual python scripts, as well as shared data or script fragments.

**pyshare/test**
Tests for the python scripts in pyshare. Using the pytest framework (http://docs.pytest.org/en/latest/) and run by typing `py.test` in the terminal.  
_Note: It may be run from any folder as it will search for tests recursively in all subfolders and run the ones found)._

### How to tab-complete

In order to get tab-completion for arguments in your script, handling of the parameter `--complete` is necessary.
The following is an example for how this is done in the `ndla-deploy` script:

    if [ "$1" = "--complete" ]; then                                                    # Check if --complete is given to script
      if [ "$#" = "1" ]; then                                                           # If only 1 argument is given, we should ..
        echo `ls -d $NDLA_DEPLOY/environments/*/ | rev | cut -d'/' -f2 | rev`           # .. list the available environments
      elif [ "$#" = "2" ]; then                                                         # If two arguments is given, the environment is complete, and we should..
        echo "$components"                                                              # .. list the available components
      fi
      exit 0                                                                            # Exit the script (do not run actual script until all arguments are completed)
    fi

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

1. If the environment is supposed to run in a separate account follow the steps specified in `CreateNewEnvironmentInSeparateAccoutnHowto.md`

### Things to rememeber when re-establishing a new environment

1. Make sure the correct IP-address to the API-server is set in `environments/{environment}/proxy.yml`
2. A proposed order of components to deploy are logged in `component_order_proposal.txt`
3. Make sure the curl-commands in `kong.txt` are run
4. Make sure the frontend projects have a setup for the project. (In particular `learningpath-frontend/htdocs/index.XXX.html`, `learningpath-frontend/nginx-default.conf`)

### Secrets

Some secrets like global access keys are encrypted in this repo using blackbox (https://github.com/StackExchange/blackbox). These files normally ends in .gpg.

In order to encrypt a new file you need to run `blackbox_register_new_file FILENAME`. (See https://github.com/StackExchange/blackbox#overview for more details).

The first time you use blackbox, you need to be enrolled as a user:

1. Install blackbox (https://github.com/StackExchange/blackbox#installation-instructions)
2. Generate a gpg-key if you don't have any.
   - On mac install gpg (`brew cask install gpgtools`, `brew install gpg`), run `gpg --gen-key`
   - Note. Be sure to use gpg version 2.1.21 or newer...
3. Follow the rest of the steps in the documentation: (https://github.com/StackExchange/blackbox#how-to-indoctrinate-a-new-user-into-the-system) WITH THE FOLLOWING CHANGE:
   - In GPG ver.2.1 the `pubring.gpg` file format was abandoned in favor of `pubring.kbx` (https://www.gnupg.org/faq/whats-new-in-2.1.html)
     Because gpg doesn't import the `kbx` format natively, you have to use this combination in order to import the keys: `gpg --keyring .blackbox/pubring.kbx --export | gpg --import` (ref. https://github.com/StackExchange/blackbox/issues/184#issuecomment-286592059)

### API Gateway

The system uses Kong as an API Gateway.
The file `config/api-gateway-config.yml` defines the configuration of the gateway.

To configure the API Gateway run the following command `ndla gateway -h` to see available commands.

#### Updating API gateway

There are a few things to consider when updating api-gateway (Kong) versions.
Before upgrading, you need to run a database migration so that the Kong database is up-to-date with the version you plan to update to.
The database migration should be run **while the old version is running**. The running version will not be affected because kong keeps all its configuration
and settings in-memory. It will only read the database on startup, and when performing configurations (as of writing this, kong latest is 0.14).

The update procedure is this:

1. Log into aws and find the autoscaling group for api-gateway, select the "Details" tab and click "Edit", then
   1. Set "Health check type" to EC2
   2. Add all available options in the "Suspended Processes" field (**very important**). This is to prevent autoscaling from triggering any automated
      deplyments while we are updating Kong and its databases. Should any automated deployments happen, your day **will** be ruined. Autoscaling will
      deploy an old Kong version which will be incompatible with the new database schema.
2. Update the `kong.version` field in `config/api-gateway-config.yml` to the **next kong version in line from your current version**. This will be the version to which
   we will migrate the databse.
3. run `$ ndla gateway migrate <environment>` to perform the database migration
4. Repeat step 2-3 until you reach the Kong-version you wish to update to. F.ex, if updating from version 0.10.1 to 0.14.1 you should run a migration for versions
   0.11, 0.12, 0.13, and 0.14.
5. Release the new version of api-gateway (`$ ndla release api-gateway`)
6. Deploy the new version (`$ ndla deploy <environment> api-gateway latest`)
7. When the deployment has finished you can run `$ ndla gateway migrate <environment> --finish` to finalize the migration.
8. When the deployment has finished, and you have verified that ~~nothing is on fire~~ everything seems fine, run `$ ndla gateway configure <environment>`
9. Verify that everything is working as it should
10. Undo the changes you did for autoscaling in step 1

### Auth0

The system uses Auth0 as an authentication service (online).
The file `config/auth0-config.yml` defines the configuration of the authentication service.

To configure Auth= run the following command `ndla auth -h` to see available commands.

### Consumer Driven Contracts

We use [pact](https://docs.pact.io/) for consumer driven contract testing.

#### Travis-CI

Applications that use pact needs url and credentials for the pact-broker.
These settings can be added as secrets manually in travis,
or by running `ndla pact update_travis_secrets` for adding to all NDLANO owned repos

#### Pact-broker webhooks

A webhook from the pact-broker is used to make sure verification happens when pacts changes.
This is a globally defined one, which calls a travis rebuild on master for the provider of the changed pact.
This works for all repos and is updated with `ndla pact update_webhooks`

### Database restore - Amazone RDS

How to restore db from point in time backup or from snapshot in the RDS (Amazone Relational Database Service) console.

_tl;dr;
Make a restore. Rename the original. Rename the restore to the original name. Reboot instance or restart/redeploy
application that uses the db._

Link to Amazon's user guide:
http://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html
http://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html
http://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/MySQL.Procedural.Importing.html

Go to the RDS console: https://eu-central-1.console.aws.amazon.com/rds/home?region=eu-central-1

**Be patient, let every operation finish before you start doing other operations especially renaming instances.**

1. Find the wanted backup either by snapshot or point in time:

###### Snapshot:

Go to the `snapshot` menu https://eu-central-1.console.aws.amazon.com/rds/home?region=eu-central-1#db-snapshots:

1. Find the wanted snapshot, and choose it.
2. `Snapshot Actions` > `Restore snapshot`
3. Give it a unique `DB Instance Identifier*` name e.g. [currentname]-restore
4. Check the Subnet Group is correct for this db
5. Check `Apply Immediately`
6. Click `Restore DB Instance`

###### Point in time:

Got to the `Instances` menu https://eu-central-1.console.aws.amazon.com/rds/home?region=eu-central-1#dbinstances:

1. Choose the DB Instance to be restored
2. `Instance Actions` > `Restore to point in time`
3. Choose restore time.
4. Give it a unique `DB Instance Identifier*` name e.g. [currentname]-restore
5. Check the Subnet Group is correct for this db
6. Check `Apply Immediately`
7. Click `Launch DB Instance`

You now should have a new DB Instance in the list of instances.

2. Rename the original db instance, aka the db that needs the restore.
   Choose it in the instance list. `Instance Actions` > `Modify`. Change the `DB Instance Identifier` to e.g. [currentname]-original
3. Modify the restored db instance. Change to the [currentname], so that the original endpoint is the same.
   Check the Security Group setting, restored instances get the default choice here. If not set to a non-default
   security group the db instance will not be connectable.
4. Reboot the entire instance or redeploy/restart the application that uses the db instance as is fitting for the current circumstances. \*Be mindfull of db changes that trigger Flyway migration. The restored db and the code may not match, and a earlier version of the application may need to be deployed, or the db schema_version table needs adjustments so that det state of the db and the flyway migration scripts match.

#### New terraform infrastructure documentation

See [kubernetes/README.md](./config/terraform/kubernetes/README.md)

## Windows setup

All configuration above applies, but here are some tips for windows users.

##### Use Bash for Windows, or any linux distro available on the windows store!

The code in this repo will not work on regular windows. You even have to check out this repository using bash to get the
scripts to work, because of a symlink in the scripts/bin directory.

##### Symlink your code from windows to linux

If you create a symlink to your code repository in the windows filesystem from the linux filesystem, you can use your favourite
programming tools in windows, but still use the scripts in this repository from bash.

##### Install Docker for windows.

The docker daemon does not run inside bash, but have to run as a service in windows. Configure your environment using
this page: https://blog.jayway.com/2017/04/19/running-docker-on-bash-on-windows/
